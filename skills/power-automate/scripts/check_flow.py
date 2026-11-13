"""Static structure check for a Power Automate flow definition (Python 3, standard library).

Reports Level 1-2 findings only (JSON and static workflow checks). It does NOT validate
connector operations, package format, platform acceptance or runtime behaviour.
Usage: python check_flow.py <file.json>   (accepts a clientdata file or a bare definition)
"""
import json, re, sys

STATUSES = {"Succeeded", "Failed", "Skipped", "TimedOut"}
LOOPS = {"Foreach", "Until"}
REF = re.compile(r"\b(?:outputs|body|actions|result)\('([^']+)'\)")
ITEMS = re.compile(r"\bitems\('([^']+)'\)")
VAR = re.compile(r"\bvariables\('([^']+)'\)")


def load(path):
    def hook(pairs):
        keys = [k for k, _ in pairs]
        for k in {k for k in keys if keys.count(k) > 1}:
            problems.append(f"duplicate JSON key '{k}'")
        return dict(pairs)
    with open(path, "rb") as f:
        raw = f.read()
    if raw.startswith(b"\xef\xbb\xbf"):
        problems.append("file starts with a UTF-8 BOM; write generated JSON as UTF-8 without BOM")
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=hook)


def children(action):
    """Yield (container_name, dict_of_child_actions) for nested containers."""
    if isinstance(action.get("actions"), dict):
        yield "actions", action["actions"]
    if isinstance(action.get("else"), dict) and isinstance(action["else"].get("actions"), dict):
        yield "else", action["else"]["actions"]
    for name, case in (action.get("cases") or {}).items():
        if isinstance(case, dict) and isinstance(case.get("actions"), dict):
            yield f"case {name}", case["actions"]
    d = action.get("default")
    if isinstance(d, dict) and isinstance(d.get("actions"), dict):
        yield "default", d["actions"]


def walk(container, path, in_loop, top, all_names, declared, container_list):
    container_list.append((path, container))
    for name, act in container.items():
        if name in all_names:
            problems.append(f"action key '{name}' is not unique across the flow")
        all_names[name] = act.get("type")
        t = act.get("type")
        if t == "InitializeVariable":
            if not top:
                problems.append(f"'{name}': Initialize variable must be at the top level")
            for v in (act.get("inputs") or {}).get("variables", []):
                declared.add(v.get("name"))
        if t == "Terminate" and in_loop:
            problems.append(f"'{name}': Terminate cannot be inside Foreach/Until")
        if t == "Until" and not (act.get("limit") or {}).get("count") and not (act.get("limit") or {}).get("timeout"):
            problems.append(f"'{name}': Until needs a limit (count and/or timeout)")
        for label, sub in children(act):
            walk(sub, f"{path}/{name}.{label}", in_loop or t in LOOPS, False, all_names, declared, container_list)


def main(path):
    global problems
    problems = []
    try:
        data = load(path)
    except OSError as e:
        print(f"Cannot read file: {e}")
        return 2
    except json.JSONDecodeError as e:
        print(f"Level 1 FAILED - invalid JSON: {e.msg} (line {e.lineno}, column {e.colno})")
        return 1
    if not isinstance(data, dict):
        print("Top-level JSON value must be an object.")
        return 1
    definition = (data.get("properties") or {}).get("definition") or data.get("definition") or data
    if "actions" not in definition and "triggers" not in definition:
        print("No triggers/actions found: not a workflow definition.")
        return 2
    if not definition.get("triggers"):
        problems.append("no trigger defined")
    all_names, declared, containers = {}, set(), []
    walk(definition.get("actions") or {}, "root", False, True, all_names, declared, containers)

    for cpath, cont in containers:  # runAfter: valid, local, acyclic
        graph = {}
        for name, act in cont.items():
            ra = act.get("runAfter")
            if ra is None:
                problems.append(f"'{name}': missing runAfter")
                ra = {}
            graph[name] = list(ra)
            for dep, sts in ra.items():
                if dep not in cont:
                    problems.append(f"'{name}': runAfter '{dep}' is not a sibling action in {cpath}")
                bad = set(sts) - STATUSES
                if bad:
                    problems.append(f"'{name}': invalid runAfter status {sorted(bad)}")
        seen, stack = set(), set()

        def dfs(n):
            if n in stack:
                return True
            if n in seen or n not in graph:
                return False
            seen.add(n); stack.add(n)
            hit = any(dfs(d) for d in graph[n])
            stack.discard(n)
            return hit
        if any(dfs(n) for n in graph):
            problems.append(f"runAfter cycle in {cpath}")

    text = json.dumps(definition)  # references in expressions
    for ref in sorted(set(REF.findall(text)) | set(ITEMS.findall(text))):
        if ref not in all_names:
            problems.append(f"expression references unknown action '{ref}'")
    for v in sorted(set(VAR.findall(text)) - declared):
        problems.append(f"expression references undeclared variable '{v}'")

    if problems:
        print(f"{len(problems)} finding(s):")
        for p in problems:
            print(" -", p)
        return 1
    print(f"OK: {len(all_names)} actions; static structure checks passed (Level 2 only).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]) if len(sys.argv) == 2 else print(__doc__) or 2)
