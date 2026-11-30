import sys
import shutil

if len(sys.argv) != 2:
    sys.exit("usage: patch-099-bundle.py <bundle-libcxx.zig>")

p = sys.argv[1]
shutil.copy(p, p + ".bak")
s = open(p).read()
orig = s


def sub(old, new, label):
    global s
    if old not in s:
        sys.exit("anchor missing: " + label)
    s = s.replace(old, new, 1)


sub('    if (args.len != 7) return error.Usage;',
    '    if (args.len != 8) return error.Usage;',
    'args count')

sub('''    const zig, const target, const optimize, const probe, const input, const output =
        .{ args[1], args[2], args[3], args[4], args[5], args[6] };''',
    '''    const zig, const target, const optimize, const libc_file, const probe, const input, const output =
        .{ args[1], args[2], args[3], args[4], args[5], args[6], args[7] };''',
    'args destructure')

sub('zig, "build-lib", "-dynamic", "-lc++", "-fstrip", "-fPIC", "--verbose-link", "-target", target, "-O", optimize, probe, emit,',
    'zig, "build-lib", "-dynamic", "-lc++", "-fstrip", "-fPIC", "--verbose-link", "--libc", libc_file, "-target", target, "-O", optimize, probe, emit,',
    'probe libc')

if s == orig:
    sys.exit("nothing changed")
open(p, 'w').write(s)
print('patched', p)
