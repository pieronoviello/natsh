# run: python test_natsh.py
import json
import os
import tempfile

os.environ["USERPROFILE"] = os.environ["HOME"] = tempfile.mkdtemp()
import natsh

# "!model default" must survive a model change made before any config file exists
natsh.load_config()
default = natsh.DEFAULT_CONFIG["model"]["gemini"]
natsh.config["model"]["gemini"] = "other"
assert natsh.DEFAULT_CONFIG["model"]["gemini"] == default

# a saved config with a retired model moves to the new default, a chosen one stays
natsh.CONFIG_FILE.parent.mkdir(parents=True)
natsh.CONFIG_FILE.write_text(json.dumps({"model": {"claude": "claude-3-haiku-20240307", "openai": "mine"},
                                         "dangerous_commands": ["del", "rmdir", "mytool"]}))
natsh.load_config()
assert natsh.config["model"]["claude"] == natsh.DEFAULT_CONFIG["model"]["claude"]
assert natsh.config["model"]["openai"] == "mine"

# a list saved by an older version keeps its own entries and gains the ones added since
assert natsh.is_dangerous_command("mytool x") and natsh.is_dangerous_command("taskkill /im a.exe")

for command in ("del a.txt", "dir && del a.txt", "rm -rf x", "powershell Remove-Item -Recurse x", "taskkill /im a.exe",
                "reg delete HKCU\\x", "git reset --hard", "powershell Format-Volume -DriveLetter D"):
    assert natsh.is_dangerous_command(command), command
for command in ("dir", "echo delta", "git log --format=%h", "copy a.txt models", "git status",
                "powershell Get-Process | Format-Table"):
    assert not natsh.is_dangerous_command(command), command

natsh.shutil.which = lambda name: name in {"git", "gh", "kubectl", "go", "find", "change"} or None
for text in ("git status", "git show HEAD", "gh pr list", "kubectl get pods", "dir"):
    assert not natsh.is_natural_language(text), text
for text in ("show all files", "open notepad", "go up", "find large files", "change the folder name", "elimina i file temporanei"):
    assert natsh.is_natural_language(text), text

assert natsh.cd_target("cd") == str(natsh.HOME)
assert natsh.cd_target('cd "my folder"') == "my folder"
assert natsh.cd_target("cd..") == ".."
assert natsh.cd_target("cd x && dir") is None
assert natsh.cd_target("dir") is None
if natsh.IS_WINDOWS:
    assert natsh.cd_target("cd /d D:\\work") == "D:\\work"
    assert natsh.cd_target("D:") == "D:\\"

assert natsh.clean_command('```json\n{"cmd": "dir /b"}\n```') == "dir /b"
print("ok")
