import subprocess, os, glob, json, shutil

# -----------------------------
# LANGUAGE BUILD + RUN COMMANDS
# -----------------------------

def build_python(file, team_dir):
    return ["python3", file]

def build_node(file, team_dir):
    return ["node", file]

def build_cpp(file, team_dir):
    # support multi-file compile (*.cpp)
    cpp_files = glob.glob(os.path.join(team_dir, "*.cpp"))
    binary = os.path.join(team_dir, "app")

    cmd = ["bash", "-c", f"g++ {' '.join(cpp_files)} -o {binary}"]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    if result.returncode != 0:
        return {"error": result.stderr}
    return [binary]

def build_java(file, team_dir):
    # compile all .java files
    java_files = glob.glob(os.path.join(team_dir, "*.java"))

    compile_cmd = ["bash", "-c", f"javac {' '.join(java_files)} -d {team_dir}"]
    result = subprocess.run(compile_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    if result.returncode != 0:
        return {"error": result.stderr}

    # determine main class (filename without path)
    main_class = os.path.splitext(os.path.basename(file))[0]
    return ["bash", "-c", f"java -cp {team_dir} {main_class}"]

def build_csharp(file, team_dir):
    # C# requires a csproj; check for it:
    csproj = glob.glob(os.path.join(team_dir, "*.csproj"))
    if not csproj:
        return {"error": "C# requires a .csproj project file inside the team folder."}

    proj = csproj[0]
    build_cmd = ["bash", "-c", f"dotnet build {proj}"]
    result = subprocess.run(build_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    if result.returncode != 0:
        return {"error": result.stderr}

    return ["bash", "-c", f"dotnet run --project {proj}"]

LANG_HANDLERS = {
    ".py": build_python,
    ".js": build_node,
    ".cpp": build_cpp,
    ".java": build_java,
    ".cs": build_csharp
}


# -----------------------------
# RUN SOLUTION FOR ONE TEST
# -----------------------------
def run_solution(command, input_data):
    if isinstance(command, dict) and "error" in command:
        return command["error"]

    try:
        proc = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        try:
            output, err = proc.communicate(input_data, timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
            return "TIMEOUT"

        if proc.returncode != 0:
            return f"RUNTIME ERROR: {err}"

        return output.strip()

    except Exception as e:
        return f"ERROR: {e}"


# -----------------------------
# RUN TEST GROUP
# -----------------------------
def run_test_group(path, command):
    results = []

    inputs = sorted(glob.glob(f"{path}/*input*.txt"))
    for test_in in inputs:
        test_out = test_in.replace("input", "output")

        with open(test_in) as f:
            inp = f.read()
        with open(test_out) as f:
            exp = f.read().strip()

        act = run_solution(command, inp)
        results.append({
            "test": os.path.basename(test_in),
            "expected": exp,
            "actual": act,
            "passed": act == exp
        })

    return results


# -----------------------------
# MAIN JUDGE LOGIC
# -----------------------------
def main():
    teams = os.listdir("submissions")
    out = {}

    # temp build directory (clean slate every run)
    if os.path.exists("/tmp_judge"):
        shutil.rmtree("/tmp_judge")
    os.makedirs("/tmp_judge", exist_ok=True)

    for t in teams:
        team_dir = f"/tmp_judge/{t}"
        os.makedirs(team_dir, exist_ok=True)

        # copy submission files into isolated folder
        for f in glob.glob(f"submissions/{t}/*"):
            shutil.copy(f, team_dir)

        files = glob.glob(f"{team_dir}/*")
        if not files:
            out[t] = {"error": "No submission files found"}
            continue

        # detect primary file (first file ending in known extension)
        main_file = None
        for f in files:
            ext = os.path.splitext(f)[1]
            if ext in LANG_HANDLERS:
                main_file = f
                break

        if not main_file:
            out[t] = {"error": "Unsupported language"}
            continue

        ext = os.path.splitext(main_file)[1]
        build_cmd = LANG_HANDLERS[ext](main_file, team_dir)

        # run sample + internal tests
        sample_results = run_test_group("tests/sample", build_cmd)
        internal_results = run_test_group("tests/internal", build_cmd)

        out[t] = {
            "sample": {
                "total": len(sample_results),
                "passed": sum(r["passed"] for r in sample_results),
                "details": sample_results
            },
            "internal": {
                "total": len(internal_results),
                "passed": sum(r["passed"] for r in internal_results),
                "details": internal_results
            }
        }

    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()