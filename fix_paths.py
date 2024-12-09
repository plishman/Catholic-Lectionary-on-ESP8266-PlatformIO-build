Import("env")
import os

def escape_paths(env):
    # Get the compiler and its flags
    compiler = env.get('CC', '')
    compiler_path = env.WhereIs(compiler)
    
    if compiler_path:
        # Properly quote the compiler path if it contains spaces
        if ' ' in compiler_path:
            env.Replace(CC='"%s"' % compiler_path)
    
    # Fix include paths
    includes = env.get('CPPPATH', [])
    new_includes = []
    for inc in includes:
        if ' ' in inc:
            new_includes.append('"%s"' % inc)
        else:
            new_includes.append(inc)
    env.Replace(CPPPATH=new_includes)
    
    # Fix library paths
    libpath = env.get('LIBPATH', [])
    new_libpath = []
    for lib in libpath:
        if ' ' in lib:
            new_libpath.append('"%s"' % lib)
        else:
            new_libpath.append(lib)
    env.Replace(LIBPATH=new_libpath)

escape_paths(env)