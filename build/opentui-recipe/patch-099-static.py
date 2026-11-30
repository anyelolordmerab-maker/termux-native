import sys
import shutil

if len(sys.argv) != 2:
    sys.exit("usage: patch-099-static-final.py <build.zig>")

p = sys.argv[1]
shutil.copy(p, p + ".bak")
s = open(p).read()
orig = s


def sub(old, new, label):
    global s
    if old not in s:
        sys.exit("anchor missing: " + label)
    s = s.replace(old, new, 1)


helper = '''fn addAndroidNdkIncludes(step: *std.Build.Step.TranslateC) void {
    const inc = android_ndk_include orelse return;
    const arch_inc = android_ndk_arch_include orelse return;
    step.addIncludePath(.{ .cwd_relative = inc });
    step.addIncludePath(.{ .cwd_relative = arch_inc });
}

'''
anchor = 'fn addTranslatedCImports('
if 'fn addAndroidNdkIncludes' not in s:
    sub(anchor, helper + anchor, 'addTranslatedCImports')

build_marker = 'pub fn build(b: *std.Build) void {'
globals_decl = '''var android_ndk_include: ?[]const u8 = null;
var android_ndk_arch_include: ?[]const u8 = null;
var android_ndk_lib: ?[]const u8 = null;
var android_bionic_compat: ?[]const u8 = null;
var android_libc_file: ?[]const u8 = null;

'''
build_opts = '''pub fn build(b: *std.Build) void {
    android_ndk_include = b.option([]const u8, "ndk-include", "NDK sysroot usr/include");
    android_ndk_arch_include = b.option([]const u8, "ndk-arch-include", "NDK sysroot usr/include/aarch64-linux-android");
    android_ndk_lib = b.option([]const u8, "ndk-lib", "NDK sysroot usr/lib/aarch64-linux-android");
    android_bionic_compat = b.option([]const u8, "bionic-compat-c", "bionic-compat.c");
    android_libc_file = b.option([]const u8, "libc-file", "Zig libc file");'''
if 'var android_ndk_include' not in s:
    sub(build_marker, globals_decl + build_opts, 'build options')

sub('    miniaudio_translate.addIncludePath(b.path("src"));\n',
    '    miniaudio_translate.addIncludePath(b.path("src"));\n    addAndroidNdkIncludes(miniaudio_translate);\n',
    'miniaudio NDK includes')

sub('    yoga_translate.addIncludePath(yoga_dep.path(""));\n',
    '    yoga_translate.addIncludePath(yoga_dep.path(""));\n    addAndroidNdkIncludes(yoga_translate);\n',
    'yoga NDK includes')

sub('    });\n    module.addImport("context_abi_c", header.createModule());',
    '    });\n    addAndroidNdkIncludes(header);\n    module.addImport("context_abi_c", header.createModule());',
    'context ABI NDK includes')

sub('''        .linux => {
            module.linkSystemLibrary("dl", .{});
            module.linkSystemLibrary("pthread", .{});
            module.linkSystemLibrary("m", .{});
        },''',
    '''        .linux => {
            if (android_ndk_lib) |dir| {
                module.addLibraryPath(.{ .cwd_relative = dir });
                // bionic: pthread/dl viven en libc; solo libm es una .so aparte.
                module.linkSystemLibrary("m", .{});
                if (android_bionic_compat) |compat| {
                    module.addCSourceFile(.{
                        .file = .{ .cwd_relative = compat },
                        .flags = &.{ "-std=c99", "-D_GNU_SOURCE" },
                    });
                }
            } else {
                module.linkSystemLibrary("dl", .{});
                module.linkSystemLibrary("pthread", .{});
                module.linkSystemLibrary("m", .{});
            }
        },''',
    'android link branch')

# Android static library must be built and bundled with Zig libc++
sub('run.addArgs(&.{ b.graph.zig_exe, zig_target, @tagName(optimize) });',
    'run.addArgs(&.{ b.graph.zig_exe, zig_target, @tagName(optimize), android_libc_file orelse "" });',
    'bundle pass libc')

if s == orig:
    sys.exit("nothing changed")
open(p, 'w').write(s)
print('patched', p)
