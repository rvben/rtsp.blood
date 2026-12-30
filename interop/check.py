"""Publish three frames to a local receiver and compare the two parsers."""
import socket
import struct
import subprocess
import sys
from contextlib import closing


def capture(stream):
    wire = bytearray()
    expected = []
    methods = []
    timestamps = set()
    with stream.makefile("rb") as reader:
        while first := reader.read(1):
            if first == b"$":
                header = reader.read(3)
                channel, size = struct.unpack("!BH", header)
                data = reader.read(size)
                if len(data) != size:
                    raise ValueError("truncated packet")
                wire.extend(first + header + data)
                if channel == 0:
                    _, pt, seq, stamp, ssrc = struct.unpack_from("!BBHII", data)
                    if pt & 127 != 96:
                        raise ValueError("unexpected payload type")
                    timestamps.add(stamp)
                    expected.append(f"RTP 96 {seq} {stamp} {ssrc}")
                continue
            request = first + reader.readline()
            wire.extend(request)
            fields = {}
            while (line := reader.readline()) != b"\r\n":
                key, value = line.decode().split(":", 1)
                fields[key.lower()] = value.strip()
                wire.extend(line)
            wire.extend(line)
            if "content-length" in fields:
                wire.extend(reader.read(int(fields["content-length"])))
            method = request.split()[0].decode()
            methods.append(method)
            seq = fields["cseq"]
            expected.append(f"{seq} {request.decode().strip()}")
            reply = f"RTSP/1.0 200 OK\r\nCSeq: {seq}\r\n"
            if method == "OPTIONS":
                reply += "Public: OPTIONS, ANNOUNCE, SETUP, RECORD, TEARDOWN\r\n"
            if method == "ANNOUNCE":
                expected.append("video 96 H264 90000")
            if method == "SETUP":
                reply += f"Transport: {fields['transport']}\r\n"
            if method in ("SETUP", "RECORD", "TEARDOWN"):
                reply += "Session: 42\r\n"
            if method == "TEARDOWN":
                break
            stream.sendall((reply + "\r\n").encode())
    if methods[:4] != ["OPTIONS", "ANNOUNCE", "SETUP", "RECORD"] or len(timestamps) != 3:
        raise ValueError(f"incomplete session: {methods}, {len(timestamps)} frames")
    return wire, expected


with closing(socket.socket()) as server:
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    server.settimeout(8)
    url = f"rtsp://127.0.0.1:{server.getsockname()[1]}/test"
    cmd = ["ffmpeg", "-nostdin", "-loglevel", "error", "-f", "lavfi", "-i",
           "testsrc2=size=128x96:rate=5", "-frames:v", "3", "-c:v", "libx264",
           "-threads", "1", "-tune", "zerolatency", "-f", "rtsp", "-rtsp_transport", "tcp", url]
    with subprocess.Popen(cmd) as publisher:
        try:
            with server.accept()[0] as stream:
                stream.settimeout(8)
                wire, expected = capture(stream)
            if publisher.wait(timeout=8):
                raise RuntimeError("FFmpeg publication failed")
        finally:
            if publisher.poll() is None:
                publisher.kill()

result = subprocess.run([sys.argv[1]], input=wire, stdout=subprocess.PIPE, check=True, timeout=5)
if result.stdout.decode().splitlines() != expected:
    raise ValueError("RTSP requests, SDP or RTP headers differed")
if subprocess.run([sys.argv[1]], input=wire[:-1], capture_output=True, timeout=5).returncode != 1:
    raise ValueError("truncated exchange was not rejected cleanly")
print("FFmpeg RTSP requests, H.264 SDP and three RTP frames matched")
