import subprocess
import re
import os
from pathlib import Path

def find_elf_file():
    """Find the most recent .elf file in the .pio/build directory"""
    build_dir = Path('.pio/build')
    if not build_dir.exists():
        raise FileNotFoundError("No .pio/build directory found. Please run this script from your PlatformIO project root.")
    
    elf_files = list(build_dir.rglob('*.elf'))
    if not elf_files:
        raise FileNotFoundError("No .elf files found in .pio/build directory")
    
    return str(max(elf_files, key=os.path.getmtime))

def get_addr2line_path():
    """Find the xtensa-lx106-elf-addr2line tool in PlatformIO's toolchain"""
    # Common paths for the tool
    possible_paths = [
        Path.home() / 'H:\\Phil\\source\\repos\\PlatformIO\\.platformio\\packages\\toolchain-xtensa\\bin\\xtensa-lx106-elf-addr2line.exe',
        Path('/H:/Phil/source/repos/PlatformIO/.platformio/packages/toolchain-xtensa/bin/xtensa-lx106-elf-addr2line.exe'),
    ]
    
    for path in possible_paths:
        if path.exists():
            return str(path)
    
    raise FileNotFoundError("Could not find xtensa-lx106-elf-addr2line tool")

def decode_stack_trace(stack_trace):
    """Decode a stack trace using addr2line"""
    # Extract addresses using regex
    addresses = re.findall(r'40[0-2][0-9a-fA-F]{5}', stack_trace)
    
    if not addresses:
        return "No valid ESP8266 addresses found in stack trace"
    
    try:
        elf_file = find_elf_file()
        addr2line = get_addr2line_path()
        
        decoded = ["Stack trace decode results:"]
        for addr in addresses:
            cmd = [addr2line, '-aipfC', '-e', elf_file, addr]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.stdout:
                decoded.append(f"\nAddress {addr}:")
                decoded.append(result.stdout.strip())
        
        return "\n".join(decoded)
    
    except FileNotFoundError as e:
        return f"Error: {str(e)}"
    except subprocess.SubprocessError as e:
        return f"Error running addr2line: {str(e)}"

def main():
    print("ESP8266 Stack Trace Decoder")
    print("Paste your stack trace below and press Ctrl+D (Unix) or Ctrl+Z (Windows) followed by Enter when done:")
    
    try:
        stack_trace = ""
        while True:
            try:
                line = input()
                stack_trace += line + "\n"
            except EOFError:
                break
        
        result = decode_stack_trace(stack_trace)
        print("\n" + result)
        
    except KeyboardInterrupt:
        print("\nDecoding cancelled")

if __name__ == "__main__":
    main()