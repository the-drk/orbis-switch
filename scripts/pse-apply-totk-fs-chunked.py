#!/usr/bin/env python3
"""Apply the opt-in TOTK large-read memory patch to the pinned PS4 Switch core.

This intentionally targets the exact source layout used by Orbis Switch's
pinned ps4-switch-emu-core. It fails closed if an anchor changes.
"""
from pathlib import Path
import sys

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
FILES = {
    "storage_h": ROOT / "src/core/hle/service/filesystem/fsp/fs_i_storage.h",
    "storage_cpp": ROOT / "src/core/hle/service/filesystem/fsp/fs_i_storage.cpp",
    "file_h": ROOT / "src/core/hle/service/filesystem/fsp/fs_i_file.h",
    "file_cpp": ROOT / "src/core/hle/service/filesystem/fsp/fs_i_file.cpp",
}

def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected one anchor, found {count}")
    return text.replace(old, new, 1)

def edit(key: str, transforms) -> None:
    path = FILES[key]
    text = path.read_text(encoding="utf-8")
    original = text
    for label, old, new in transforms:
        text = replace_once(text, old, new, label)
    if text == original:
        raise RuntimeError(f"{path}: no changes made")
    path.write_text(text, encoding="utf-8")

edit("storage_h", [
    ("storage includes", "#pragma once\n", "#pragma once\n\n#include <algorithm>\n#include <memory>\n\n#include \"core/memory.h\"\n",),
    ("storage helper insertion", "namespace Service::FileSystem {\n", """namespace Service::FileSystem {

/// PS4 large-read path: avoid allocating a host buffer the size of a large guest output buffer.
/// The guest memory is written in bounded pieces through Memory::WriteBlock.
bool FsReadChunkedEnabled();
inline constexpr size_t FsReadChunkedThreshold = size_t{8} << 20;
inline constexpr size_t FsReadChunkBytes = size_t{4} << 20;

template <typename ReadFn>
s64 FsReadChunkedToGuest(Core::Memory::Memory& memory, u64 address, size_t length, ReadFn&& read) {
    const auto chunk = std::make_unique<u8[]>((std::min)(length, FsReadChunkBytes));
    size_t done = 0;
    while (done < length) {
        const size_t want = (std::min)(length - done, FsReadChunkBytes);
        const s64 got = read(chunk.get(), want, done);
        if (got < 0) {
            return got;
        }
        if (got > 0) {
            memory.WriteBlock(address + done, chunk.get(), static_cast<size_t>(got));
        }
        done += static_cast<size_t>(got);
        if (static_cast<size_t>(got) < want) {
            break;
        }
    }
    return static_cast<s64>(done);
}
"""),
    ("storage method declaration", "    Result GetSize(Out<u64> out_size);\n", "    Result GetSize(Out<u64> out_size);\n    void ReadChunked(HLERequestContext& ctx);\n"),
])

edit("file_h", [
    ("file method declaration", "                s64 size);\n", "                s64 size);\n    void ReadChunked(HLERequestContext& ctx);\n"),
])

edit("storage_cpp", [
    ("storage includes", "#include \"core/file_sys/errors.h\"\n", """#include <algorithm>
#include <vector>

#include \"common/overflow.h\"
#include \"core/file_sys/errors.h\"
#include \"core/hle/service/ipc_helpers.h\"
"""),
    ("storage PS4 trace declaration", "#include \"core/hle/service/filesystem/fsp/fs_i_storage.h\"\n", """#include \"core/hle/service/filesystem/fsp/fs_i_storage.h\"

#ifdef __OPENORBIS__
#include <sys/stat.h>
extern \"C\" __attribute__((weak)) void ps4_boot_trace(const char* line);
#endif
"""),
    ("storage feature switch", "namespace Service::FileSystem {\n\n", """namespace Service::FileSystem {

bool FsReadChunkedEnabled() {
    static const bool enabled = [] {
#ifdef __OPENORBIS__
        struct stat st;
        const bool on = stat("/data/switch-emu/fs-read-unchunked", &st) != 0;
        if (ps4_boot_trace) {
            ps4_boot_trace(on
                ? "fs: chunked reads on (8 MiB threshold, 4 MiB bounded host buffer; off: fs-read-unchunked)"
                : "fs: chunked reads off (fs-read-unchunked)");
        }
        return on;
#else
        return false;
#endif
    }();
    return enabled;
}

"""),
    ("storage handler registration", "{0, D<&IStorage::Read>, \"Read\"},", "{0, FsReadChunkedEnabled() ? &IStorage::ReadChunked : D<&IStorage::Read>, \"Read\"},"),
    ("storage method insertion", "Result IStorage::GetSize(Out<u64> out_size) {", """void IStorage::ReadChunked(HLERequestContext& ctx) {
    IPC::RequestParser rp{ctx};
    const s64 offset = rp.Pop<s64>();
    const s64 length = rp.Pop<s64>();
    LOG_DEBUG(Service_FS, "called, offset={:#x}, length={}", offset, length);

    const auto finish = [&ctx](Result result) {
        IPC::ResponseBuilder rb{ctx, 2};
        rb.Push(result);
    };
    const bool has_buffer = !ctx.BufferDescriptorB().empty() && ctx.BufferDescriptorB()[0].Size() != 0;
    const size_t buffer_size = has_buffer ? ctx.BufferDescriptorB()[0].Size() : 0;
    if (length < 0) {
        finish(FileSys::ResultInvalidSize);
        return;
    }
    if (offset < 0) {
        finish(FileSys::ResultInvalidOffset);
        return;
    }
    if (buffer_size < FsReadChunkedThreshold) {
        std::vector<u8> buffer(buffer_size);
        if (buffer_size != 0) {
            backend->Read(buffer.data(), (std::min)(static_cast<size_t>(length), buffer_size),
                          static_cast<size_t>(offset));
            ctx.WriteBufferB(buffer.data(), buffer_size, 0);
        }
        finish(ResultSuccess);
        return;
    }
    const size_t total = (std::min)(static_cast<size_t>(length), buffer_size);
    if (!Common::CanAddWithoutOverflow<s64>(offset, static_cast<s64>(total))) {
        finish(FileSys::ResultOutOfRange);
        return;
    }
    FsReadChunkedToGuest(ctx.GetMemory(), ctx.BufferDescriptorB()[0].Address(), total,
                         [this, offset](u8* host, size_t size, size_t pos) -> s64 {
                             return static_cast<s64>(backend->Read(host, size, static_cast<size_t>(offset) + pos));
                         });
    finish(ResultSuccess);
}

Result IStorage::GetSize(Out<u64> out_size) {"""),
])

edit("file_cpp", [
    ("file includes", "#include \"core/file_sys/errors.h\"\n", """#include <algorithm>
#include <vector>

#include \"common/overflow.h\"
#include \"core/file_sys/errors.h\"
#include \"core/hle/service/ipc_helpers.h\"
"""),
    ("file handler registration", "{0, D<&IFile::Read>, \"Read\"},", "{0, FsReadChunkedEnabled() ? &IFile::ReadChunked : D<&IFile::Read>, \"Read\"},"),
    ("file method insertion", "Result IFile::Write(\n", """void IFile::ReadChunked(HLERequestContext& ctx) {
    IPC::RequestParser rp{ctx};
    const FileSys::ReadOption option{static_cast<u32>(rp.Pop<u64>())};
    const s64 offset = rp.Pop<s64>();
    const s64 size = rp.Pop<s64>();
    LOG_DEBUG(Service_FS, "called, option={}, offset={:#x}, length={}", option.value, offset, size);

    s64 out_size = 0;
    const auto finish = [&ctx, &out_size](Result result) {
        IPC::ResponseBuilder rb{ctx, 4};
        rb.Push(result);
        rb.Push(out_size);
    };
    const bool has_buffer = !ctx.BufferDescriptorB().empty() && ctx.BufferDescriptorB()[0].Size() != 0;
    const size_t buffer_size = has_buffer ? ctx.BufferDescriptorB()[0].Size() : 0;
    if (buffer_size < FsReadChunkedThreshold) {
        std::vector<u8> buffer(buffer_size);
        size_t read = 0;
        const Result result = backend->Read(&read, offset, buffer_size != 0 ? buffer.data() : nullptr,
                                            buffer_size != 0 ? (std::min)(static_cast<size_t>(size), buffer_size)
                                                             : static_cast<size_t>(size),
                                            option);
        if (result.IsSuccess()) {
            out_size = static_cast<s64>(read);
        }
        if (buffer_size != 0) {
            ctx.WriteBufferB(buffer.data(), buffer_size, 0);
        }
        finish(result);
        return;
    }
    if (size < 0) {
        finish(FileSys::ResultOutOfRange);
        return;
    }
    const size_t total = (std::min)(static_cast<size_t>(size), buffer_size);
    if (total == 0) {
        finish(ResultSuccess);
        return;
    }
    if (offset < 0 || !Common::CanAddWithoutOverflow<s64>(offset, static_cast<s64>(total))) {
        finish(FileSys::ResultOutOfRange);
        return;
    }
    Result error = ResultSuccess;
    const s64 done = FsReadChunkedToGuest(
        ctx.GetMemory(), ctx.BufferDescriptorB()[0].Address(), total,
        [this, offset, &option, &error](u8* host, size_t piece, size_t pos) -> s64 {
            size_t read = 0;
            const Result result = backend->Read(&read, offset + static_cast<s64>(pos), host, piece, option);
            if (result.IsError()) {
                error = result;
                return -1;
            }
            return static_cast<s64>(read);
        });
    if (error.IsError()) {
        finish(error);
        return;
    }
    out_size = done;
    finish(ResultSuccess);
}

Result IFile::Write(
"""),
])

print("Applied TOTK bounded filesystem-read transformations to four pinned-core files.")
