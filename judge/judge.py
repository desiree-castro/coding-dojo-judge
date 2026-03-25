import subprocess, os, glob, json, shutil

# -----------------------------
# LANGUAGE BUILD + RUN COMMANDS
# -----------------------------

def build_python(file, team_dir):
    return ["python3", file]

def build_node(file, team_dir):
    return ["node", file]

def build_cpp(file, team_dir):
    cpp_files = glob.glob(os.path.join(team_dir, "*.cpp"))
    binary = os.path.join(team_dir, "app")

    cmd = ["bash", "-c", f"g++ {' '.join(cpp_files)} -o {binary}"]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    if result.returncode != 0:
        return {"error": "BUILD_ERROR", "stderr": result.stderr}
    return [binary]

def build_java(file, team_dir):
    java_files = glob.glob(os.path.join(team_dir, "*.java"))

    compile_cmd = ["bash", "-c", f"javac {' '.join(java_files)} -d {team_dir}"]
    result = subprocess.run(compile_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    if result.returncode != 0:
        return {"error": "BUILD_ERROR", "stderr": result.stderr}

    main_class = os.path.splitext(os.path.basename(file))[0]
    return ["bash", "-c", f"java -cp {team_dir} {main_class}"]

def build_csharp(file, team_dir):
    csproj = glob.glob(os.path.join(team_dir, "*.csproj"))
    if not csproj:
        return {"error": "BUILD_ERROR", "stderr": "C# requires a .csproj file"}

    proj = csproj[0]
    build_cmd = ["bash", "-c", f"dotnet build {proj}"]
    result = subprocess.run(build_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    if result.returncode != 0:
        return {"error": "BUILD_ERROR", "stderr": result.stderr}

    return ["bash", "-c", f"dotnet run --project {proj}"]

LANG_HANDLERS = {
    ".py": build_python,
    ".js": build_node,
    ".cpp": build_cpp,
    ".java": build_java,
    ".cs": build_csharp,
}

# -----------------------------
# RUN SOLUTION FOR ONE TEST
# -----------------------------
def run_solution(command, input_data):
    # Build failure previously
    if isinstance(command, dict) and "error" in command:
        return command

    try:
        proc = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        try:
            stdout, stderr = proc.communicate(input_data, timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
            return {
                "error": "TIMEOUT",
                "stdout": "",
                "stderr": "",
                "exit_code": None
            }

        # Runtime failure
        if proc.returncode != 0:
            return {
                "error": "RUNTIME_EXCEPTION",
                "stdout": stdout.strip(),
                "stderr": stderr.strip(),
                "exit_code": proc.returncode
            }

        # Success
        return {
            "stdout": stdout.strip(),
            "stderr": "",
            "exit_code": 0
        }

    except Exception as e:
        return {
            "error": "JUDGE_ERROR",
            "exception": str(e)
        }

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

        result = run_solution(command, inp)

        # If success, extract stdout
        if "stdout" in result and result.get("error") is None:
            actual = result["stdout"]
        else:
            actual = result  # contains error dict

        if exp == "EXCEPTION":
            passed = isinstance(actual, dict) and actual.get("error") == "RUNTIME_EXCEPTION"
        else:
            passed = isinstance(actual, str) and actual == exp

        results.append({
            "test": os.path.basename(test_in),
            "expected": exp,
            "actual": actual,
            "passed": passed
        })

    return results

# -----------------------------
# MAIN JUDGE LOGIC
# -----------------------------
def main():
    teams = [
        t for t in os.listdir("submissions")
        if os.path.isdir(os.path.join("submissions", t))
    ]

    out = {}

    # Clean temp build directory
    if os.path.exists("/tmp_judge"):
        shutil.rmtree("/tmp_judge")
    os.makedirs("/tmp_judge", exist_ok=True)

    for t in teams:
        team_dir = f"/tmp_judge/{t}"
        os.makedirs(team_dir, exist_ok=True)

        # Copy into isolated sandbox
        for f in glob.glob(f"submissions/{t}/*"):
            shutil.copy(f, team_dir)

        files = glob.glob(f"{team_dir}/*")
        if not files:
            out[t] = {"error": "NO_SUBMISSION_FILES"}
            continue

        main_file = None
        for f in files:
            ext = os.path.splitext(f)[1]
            if ext in LANG_HANDLERS:
                main_file = f
                break

        if not main_file:
            out[t] = {"error": "UNSUPPORTED_LANGUAGE"}
            continue

        build_cmd = LANG_HANDLERS[ext](main_file, team_dir)

        # run tests
        sample = run_test_group("tests/sample", build_cmd)
        internal = run_test_group("tests/internal", build_cmd)

        out[t] = {
            "sample": {
                "total": len(sample),
                "passed": sum(1 for r in sample if r["passed"]),
                "details": sample
            },
            "internal": {
                "total": len(internal),
                "passed": sum(1 for r in internal if r["passed"]),
                "details": internal
            }
        }

    # Write to results.json
    with open("results.json", "w") as f:
        json.dump(out, f, indent=2)

    print("Results saved to results.json")

if __name__ == "__main__":
    main()