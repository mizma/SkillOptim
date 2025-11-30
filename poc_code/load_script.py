# main_script.py
import importlib.util
import sys

def load_function_from_file(filepath, function_name):
    # Extract module name from file path
    module_name = filepath.stem if hasattr(filepath, 'stem') else filepath.split('/')[-1].split('.')[0]

    spec = importlib.util.spec_from_file_location(module_name, filepath)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)

    if hasattr(module, function_name):
        return getattr(module, function_name)
    else:
        raise AttributeError(f"Function '{function_name}' not found in {filepath}")

# Usage
from pathlib import Path

script_path = Path("external_script.py")
print(script_path)
func = load_function_from_file(script_path, "my_fixed_function")
result = func()  # Call the function
print(result)
