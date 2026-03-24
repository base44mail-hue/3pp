import sys
import os
import random
import time
import math
import json
import re
import subprocess

# Colors for a "very good" console experience
class Colors:
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

class StopIterationException(Exception): pass
class SkipIterationException(Exception): pass

class ThreePlusPlusInterpreter:
    def __init__(self):
        self.variables = {}
        self.functions = {}
        # The permanent home of 3++ is C:\3pp
        self.home_dir = "C:\\3pp"
        self.persistence_file = os.path.join(self.home_dir, "3pp_memory.json")
        self.permanent_memory = self.load_persistence()
        self.running = False
        self.lines = []
        self.pc = 0
        self.last_condition_met = False
        self.imported_files = set()

    def load_persistence(self):
        if os.path.exists(self.persistence_file):
            try:
                with open(self.persistence_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def save_persistence(self):
        with open(self.persistence_file, 'w') as f:
            json.dump(self.permanent_memory, f)

    def log(self, message):
        print(f"{Colors.GREEN}{message}{Colors.END}")

    def error(self, message):
        print(f"{Colors.RED}{Colors.BOLD}3++ noticed a small bug: {message}{Colors.END}")

    def get_value(self, token):
        token = token.strip()
        if not token:
            return None
        if token.startswith('"') and token.endswith('"'):
            return token[1:-1]
        try:
            if '.' in token:
                return float(token)
            return int(token)
        except ValueError:
            if token in self.variables:
                return self.variables[token]
            return token

    def parse_tokens(self, line):
        return re.findall(r'"[^"]*"|\S+', line)

    def find_block_end(self, start_pc):
        depth = 1
        for i in range(start_pc + 1, len(self.lines)):
            line = self.lines[i].strip()
            if not line or line.startswith("##"): continue
            tokens = self.parse_tokens(line)
            if not tokens: continue
            
            cmd = tokens[0]
            if cmd in ["when", "loop", "make"]:
                depth += 1
            elif cmd in ["end", "finish"]:
                depth -= 1
                if depth == 0:
                    return i
        return -1

    def execute_line(self, line_idx):
        if line_idx >= len(self.lines):
            return line_idx + 1
            
        line = self.lines[line_idx].strip()
        if not line or line.startswith("##"):
            return line_idx + 1

        tokens = self.parse_tokens(line)
        if not tokens:
            return line_idx + 1

        cmd = tokens[0]

        try:
            if cmd == "launch":
                self.running = True
                return line_idx + 1
            elif cmd == "done":
                self.running = False
                return len(self.lines)
            
            if not self.running:
                return line_idx + 1

            # [SPECIAL 3++ POWERS]
            if cmd == "import":
                filename = self.get_value(tokens[1])
                if not filename.endswith(".3pp"): filename += ".3pp"
                if filename not in self.imported_files:
                    self.imported_files.add(filename)
                    if os.path.exists(filename):
                        with open(filename, 'r', encoding='utf-8') as f:
                            lib_code = f.read()
                        old_lines = self.lines
                        self.run_file(filename, nested=True)
                        self.lines = old_lines
                    else:
                        self.error(f"Library {filename} not found.")
                return line_idx + 1

            # [OUTPUT]
            elif cmd == "show":
                val = self.get_value(" ".join(tokens[1:]))
                self.log(val)
            elif cmd == "shout":
                val = str(self.get_value(" ".join(tokens[1:]))).upper()
                self.log(val)
            elif cmd == "whisper":
                val = str(self.get_value(" ".join(tokens[1:]))).lower()
                self.log(val)
            elif cmd == "draw":
                shape = tokens[1]
                if shape == "square":
                    self.log("#####\n#   #\n#   #\n#   #\n#####")
                elif shape == "circle":
                    self.log("  ***  \n *   * \n*     *\n *   * \n  ***  ")
                else:
                    self.log(f"Drawing {shape}...")
            elif cmd == "display":
                var_name = tokens[1]
                val = self.variables.get(var_name, "undefined")
                self.log(f"{var_name} = {val}")

            # [VARIABLES & MATH]
            elif cmd == "set":
                var_name = tokens[1]
                if len(tokens) > 2:
                    val_str = " ".join(tokens[3:]) if tokens[2] == "=" else " ".join(tokens[2:])
                    self.variables[var_name] = self.get_value(val_str)
            elif cmd == "add":
                val = self.get_value(tokens[1])
                target = tokens[3]
                self.variables[target] = self.get_value(target) + val
            elif cmd == "sub":
                val = self.get_value(tokens[1])
                target = tokens[3]
                self.variables[target] = self.get_value(target) - val
            elif cmd == "mul":
                val = self.get_value(tokens[1])
                target = tokens[3]
                self.variables[target] = self.get_value(target) * val
            elif cmd == "div":
                val = self.get_value(tokens[1])
                target = tokens[3]
                self.variables[target] = self.get_value(target) / val
            elif cmd == "power":
                base = self.get_value(tokens[1])
                exp = self.get_value(tokens[3])
                self.variables[tokens[3]] = base ** exp
            elif cmd == "root":
                val = self.get_value(tokens[1])
                self.variables[tokens[1]] = math.sqrt(val)
            elif cmd == "random":
                min_v = self.get_value(tokens[1])
                max_v = self.get_value(tokens[2])
                res = random.randint(int(min_v), int(max_v))
                if "->" in tokens:
                    self.variables[tokens[tokens.index("->")+1]] = res
                else:
                    self.variables["last_random"] = res

            # [INPUT]
            elif cmd == "ask":
                prompt = self.get_value(tokens[1])
                res = input(f"{Colors.YELLOW}{prompt} {Colors.END}")
                if "->" in tokens:
                    self.variables[tokens[tokens.index("->")+1]] = res
            elif cmd == "listen":
                res = input()
                if "->" in tokens:
                    self.variables[tokens[tokens.index("->")+1]] = res
            elif cmd == "grabnum":
                prompt = self.get_value(tokens[1])
                res = input(f"{Colors.YELLOW}{prompt} {Colors.END}")
                try:
                    num = float(res) if '.' in res else int(res)
                    if "->" in tokens:
                        self.variables[tokens[tokens.index("->")+1]] = num
                except:
                    self.error("That's not a number!")

            # [LOGIC & FLOW]
            elif cmd == "when":
                v1 = self.get_value(tokens[1])
                v2 = self.get_value(tokens[3])
                self.last_condition_met = (v1 == v2)
                if self.last_condition_met:
                    return line_idx + 1
                else:
                    return self.find_next_branch(line_idx)
            
            elif cmd == "also":
                if tokens[1] == "when":
                    if self.last_condition_met:
                        return self.find_next_branch(line_idx)
                    v1 = self.get_value(tokens[2])
                    v2 = self.get_value(tokens[4])
                    self.last_condition_met = (v1 == v2)
                    if self.last_condition_met:
                        return line_idx + 1
                    else:
                        return self.find_next_branch(line_idx)

            elif cmd == "otherwise":
                if self.last_condition_met:
                    return self.find_block_end_from_branch(line_idx)
                else:
                    return line_idx + 1

            elif cmd == "loop":
                block_end = self.find_block_end(line_idx)
                if tokens[2] == "times":
                    n = int(self.get_value(tokens[1]))
                    for _ in range(n):
                        try:
                            self.execute_block(line_idx + 1, block_end)
                        except StopIterationException: break
                        except SkipIterationException: continue
                    return block_end + 1
                elif tokens[1] == "while":
                    v1_name = tokens[2]
                    v2_val = self.get_value(tokens[4])
                    while self.get_value(v1_name) == v2_val:
                        try:
                            self.execute_block(line_idx + 1, block_end)
                        except StopIterationException: break
                        except SkipIterationException: continue
                    return block_end + 1
                elif tokens[1] == "for":
                    var_name = tokens[2]
                    list_name = tokens[4]
                    items = self.variables.get(list_name, [])
                    for item in items:
                        self.variables[var_name] = item
                        try:
                            self.execute_block(line_idx + 1, block_end)
                        except StopIterationException: break
                        except SkipIterationException: continue
                    return block_end + 1

            elif cmd == "stop": raise StopIterationException()
            elif cmd == "skip": raise SkipIterationException()

            elif cmd == "end" or cmd == "finish":
                return line_idx + 1

            # [FUNCTIONS]
            elif cmd == "make":
                func_name = tokens[1]
                block_end = self.find_block_end(line_idx)
                self.functions[func_name] = (self.lines, line_idx + 1, block_end)
                return block_end + 1
            
            elif cmd == "send":
                val = self.get_value(tokens[1])
                func_name = tokens[3]
                self.variables["arg"] = val
                self.execute_function(func_name)
            
            elif cmd == "go":
                self.execute_function(tokens[1])
            
            elif cmd == "give":
                if tokens[1] == "back":
                    self.variables["result"] = self.get_value(tokens[2])
                    return len(self.lines)

            # [LISTS & DATA]
            elif cmd == "list":
                self.variables[tokens[1]] = []
            elif cmd == "push":
                val = self.get_value(tokens[1])
                self.variables[tokens[3]].append(val)
            elif cmd == "pop":
                self.variables[tokens[1]].pop()
            elif cmd == "get":
                lst = self.variables[tokens[1]]
                idx = int(self.get_value(tokens[3]))
                res = lst[idx]
                if "->" in tokens: self.variables[tokens[tokens.index("->")+1]] = res
            elif cmd == "size":
                lst = self.variables[tokens[2]]
                res = len(lst)
                if "->" in tokens: self.variables[tokens[tokens.index("->")+1]] = res
            elif cmd == "sort": self.variables[tokens[1]].sort()
            elif cmd == "reverse": self.variables[tokens[1]].reverse()
            elif cmd == "find":
                val = self.get_value(tokens[1])
                lst = self.variables[tokens[3]]
                try: res = lst.index(val)
                except ValueError: res = -1
                if "->" in tokens: self.variables[tokens[tokens.index("->")+1]] = res

            # [STRINGS]
            elif cmd == "join":
                v1 = self.get_value(tokens[1])
                v2 = self.get_value(tokens[3])
                if isinstance(v1, list) and isinstance(v2, list):
                    res = v1 + v2
                else:
                    res = str(v1) + str(v2)
                if "->" in tokens: self.variables[tokens[tokens.index("->")+1]] = res
            elif cmd == "length":
                val = str(self.get_value(tokens[2]))
                res = len(val)
                if "->" in tokens: self.variables[tokens[tokens.index("->")+1]] = res
            elif cmd == "uppercase":
                val = str(self.get_value(tokens[1]))
                self.variables[tokens[1]] = val.upper()
            elif cmd == "lowercase":
                val = str(self.get_value(tokens[1]))
                self.variables[tokens[1]] = val.lower()
            elif cmd == "cut":
                val = str(self.get_value(tokens[1]))
                n = int(self.get_value(tokens[3]))
                m = int(self.get_value(tokens[5]))
                res = val[n:m]
                if "->" in tokens: self.variables[tokens[tokens.index("->")+1]] = res
            elif cmd == "replace":
                old = self.get_value(tokens[1])
                new = self.get_value(tokens[3])
                target = tokens[5]
                val = str(self.variables[target])
                self.variables[target] = val.replace(str(old), str(new))

            # [FILES & SYSTEM]
            elif cmd == "save":
                filename = self.get_value(tokens[1])
                val = self.variables.get(tokens[2])
                with open(filename, 'w') as f: f.write(str(val))
            elif cmd == "load":
                filename = self.get_value(tokens[1])
                with open(filename, 'r') as f: res = f.read()
                if "->" in tokens: self.variables[tokens[tokens.index("->")+1]] = res
            elif cmd == "wait": time.sleep(float(self.get_value(tokens[1])))
            elif cmd == "beep": print('\a', end='', flush=True)
            elif cmd == "clear": os.system('cls' if os.name == 'nt' else 'clear')

            # [SPECIAL]
            elif cmd == "superloop":
                tokens[0] = "loop"
                return self.execute_line(line_idx)
            elif cmd == "remember":
                var_name = tokens[1]
                self.permanent_memory[var_name] = self.variables.get(var_name)
                self.save_persistence()
            elif cmd == "recall":
                var_name = tokens[1]
                self.variables[var_name] = self.permanent_memory.get(var_name)
            elif cmd == "mega":
                expr = " ".join(tokens[1:])
                match = re.match(r"(\w+)\s*([\+\-\*/])\s*(\w+)", expr)
                if match:
                    v1 = self.get_value(match.group(1))
                    op = match.group(2)
                    v2 = self.get_value(match.group(3))
                    res = 0
                    if op == '+': res = v1 + v2
                    elif op == '-': res = v1 - v2
                    elif op == '*': res = v1 * v2
                    elif op == '/': res = v1 / v2
                    self.log(res)

        except (StopIterationException, SkipIterationException): raise
        except Exception as e: self.error(str(e))
        return line_idx + 1

    def find_next_branch(self, start_pc):
        depth = 0
        for i in range(start_pc + 1, len(self.lines)):
            line = self.lines[i].strip()
            if not line or line.startswith("##"): continue
            tokens = self.parse_tokens(line)
            if not tokens: continue
            cmd = tokens[0]
            if cmd in ["when", "loop", "make"]: depth += 1
            elif cmd in ["end", "finish"]:
                if depth == 0: return i
                depth -= 1
            elif depth == 0 and (cmd == "also" or cmd == "otherwise"):
                return i
        return len(self.lines)

    def find_block_end_from_branch(self, start_pc):
        depth = 0
        for i in range(start_pc + 1, len(self.lines)):
            line = self.lines[i].strip()
            if not line or line.startswith("##"): continue
            tokens = self.parse_tokens(line)
            if not tokens: continue
            cmd = tokens[0]
            if cmd in ["when", "loop", "make"]: depth += 1
            elif cmd in ["end", "finish"]:
                if depth == 0: return i
                depth -= 1
        return len(self.lines)

    def execute_block(self, start, end):
        idx = start
        while idx < end:
            idx = self.execute_line(idx)

    def execute_function(self, func_name):
        if func_name in self.functions:
            lines, start, end = self.functions[func_name]
            old_lines = self.lines
            self.lines = lines
            self.execute_block(start, end)
            self.lines = old_lines
        else:
            self.error(f"Function {func_name} not found.")

    def run_file(self, filename, func_name=None, nested=False):
        if not os.path.exists(filename):
            print(f"File {filename} not found.")
            return
        with open(filename, 'r', encoding='utf-8') as f:
            code = f.read()
        
        prev_lines = self.lines
        self.lines = code.split('\n')
        
        for i, line in enumerate(self.lines):
            line = line.strip()
            if line.startswith("make"):
                tokens = self.parse_tokens(line)
                name = tokens[1]
                end = self.find_block_end(i)
                self.functions[name] = (self.lines, i + 1, end)

        if func_name:
            self.running = True
            self.execute_function(func_name)
        elif not nested:
            self.pc = 0
            while self.pc < len(self.lines):
                self.pc = self.execute_line(self.pc)
        
        if nested:
            self.lines = prev_lines

    def console(self):
        print(f"{Colors.CYAN}{Colors.BOLD}Welcome to the 3++ Interactive Console!{Colors.END}")
        print(f"{Colors.YELLOW}Type 'done' to exit.{Colors.END}")
        self.running = True
        
        buffer = []
        in_block = False
        
        while True:
            try:
                prompt = f"{Colors.CYAN}3++ > {Colors.END}" if not in_block else f"{Colors.CYAN}...   {Colors.END}"
                line = input(prompt)
                
                if line.strip() == "done":
                    break
                if not line.strip() and not in_block:
                    continue
                
                tokens = self.parse_tokens(line)
                if tokens and tokens[0] in ["when", "loop", "make"]:
                    in_block = True
                    buffer.append(line)
                    continue
                
                if tokens and tokens[0] in ["end", "finish"]:
                    in_block = False
                    buffer.append(line)
                    self.lines = buffer
                    self.execute_block(0, len(self.lines))
                    buffer = []
                    continue
                
                if in_block:
                    buffer.append(line)
                else:
                    self.lines = [line]
                    self.execute_line(0)
                    
            except EOFError:
                break
            except KeyboardInterrupt:
                print("\n")
                buffer = []
                in_block = False
                continue
            except Exception as e:
                self.error(str(e))
                buffer = []
                in_block = False

def install():
    # The target directory for the global command
    home_dir = "C:\\3pp"
    if not os.path.exists(home_dir):
        os.makedirs(home_dir)
        
    script_path = os.path.abspath(__file__)
    target_script = os.path.join(home_dir, "3pp.py")
    python_exe = sys.executable
    
    # 1. Copy the interpreter and module to the permanent home
    if script_path != target_script:
        import shutil
        shutil.copy2(script_path, target_script)
        # Also copy the PowerShell module if it exists in the source dir
        source_psm1 = os.path.join(os.path.dirname(script_path), "ThreePlusPlus.psm1")
        target_psm1 = os.path.join(home_dir, "ThreePlusPlus.psm1")
        if os.path.exists(source_psm1):
            shutil.copy2(source_psm1, target_psm1)
        print(f"{Colors.GREEN}Copied 3pp to {home_dir}{Colors.END}")

    # 2. Create a robust 3pp.bat in C:\3pp
    bat_content = f'@echo off\n"{python_exe}" "{target_script}" %*'
    bat_file = os.path.join(home_dir, "3pp.bat")
    with open(bat_file, "w") as f:
        f.write(bat_content)
    
    # 3. Add C:\3pp to the User's PATH if not already there
    try:
        current_path = os.environ.get('PATH', '')
        if home_dir not in current_path:
            subprocess.run(['setx', 'PATH', f'{current_path};{home_dir}'], check=True, capture_output=True)
            print(f"{Colors.GREEN}Successfully added {home_dir} to your Windows PATH!{Colors.END}")
        else:
            print(f"{Colors.YELLOW}{home_dir} is already in your Windows PATH.{Colors.END}")
    except Exception as e:
        print(f"{Colors.RED}Failed to update PATH: {e}{Colors.END}")

    # 4. Create a PowerShell Module
    ps_content = f'''$modulePath = "C:\\3pp\\ThreePlusPlus.psm1"
if (Test-Path $modulePath) {{
    Import-Module $modulePath -Force
}} else {{
    # Fallback for old version
    $scriptPath = "{target_script}"
    $pythonExe = "{python_exe}"
    function 3pp {{ & $pythonExe $scriptPath $args }}
    function 3pp-console {{ & $pythonExe $scriptPath console }}
}}'''
    ps_file = os.path.join(home_dir, "3pp.psm1")
    with open(ps_file, "w") as f:
        f.write(ps_content)
        
    print(f"{Colors.GREEN}3pp.bat and 3pp.psm1 have been created in {home_dir}{Colors.END}")
    print(f"You may need to {Colors.BOLD}restart your terminal{Colors.END} for the changes to take effect.")
    print(f"Then you can type '{Colors.CYAN}3pp{Colors.END}' from ANY folder in CMD or PowerShell!")

def main():
    VERSION = "1.0.0"
    if len(sys.argv) < 2:
        print(f"{Colors.CYAN}3++ CLI v{VERSION}{Colors.END}")
        print("Usage:")
        print("  3pp run [file] [func]  - Runs a 3++ program")
        print("  3pp console            - Starts the interactive console")
        print("  3pp test [file]        - Runs a program and checks for errors")
        print("  3pp edit [file]        - Opens in editor")
        print("  3pp install            - Sets up commands")
        print("  3pp list               - Lists .3pp files in current dir")
        print("  3pp version            - Shows version")
        return

    cmd = sys.argv[1]
    
    if cmd == "install":
        install()
    elif cmd == "console":
        interpreter = ThreePlusPlusInterpreter()
        interpreter.console()
    elif cmd == "version":
        print(f"version {VERSION}")
    elif cmd == "list":
        files = [f for f in os.listdir('.') if f.endswith('.3pp')]
        for f in files: print(f"- {f}")
    elif cmd == "test":
        if len(sys.argv) < 3: return
        print(f"Testing {sys.argv[2]}...")
        interpreter = ThreePlusPlusInterpreter()
        interpreter.run_file(sys.argv[2])
        print("Test complete.")
    elif cmd == "run":
        if len(sys.argv) < 3: return
        interpreter = ThreePlusPlusInterpreter()
        interpreter.run_file(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif cmd == "edit":
        if len(sys.argv) < 3: return
        if os.name == 'nt': subprocess.Popen(['notepad.exe', sys.argv[2]])
        else: subprocess.call([os.environ.get('EDITOR', 'nano'), sys.argv[2]])
    elif os.path.exists(cmd):
        interpreter = ThreePlusPlusInterpreter()
        interpreter.run_file(cmd, sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        print(f"Unknown command: {cmd}")

if __name__ == "__main__":
    main()
