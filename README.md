# rtsp

Build RTSP clients and handle RTSP messages, SDP and RTP in Blood.

## Install

```sh
blood pkg add github:rvben/rtsp.blood@v0.1.0 --name rtsp
```

This workspace uses Blood 0.0.23.

## Usage

Use `Client` to negotiate camera streams, `Description.parse` for SDP and
`next_piece` to read requests, responses and interleaved RTP packets.
The caller supplies transport, timestamps in microseconds and random values.
The client handles RTSP 1.0 over TCP, with interleaved media or separate UDP
ports. It exposes H.264 and H.265 parameter sets as individual NAL units.

The example reads a response and its sequence number. Keep incomplete input
for the next read. On a complete piece advance to `to`. Packet offsets refer to
the input buffer. See [the tests](rtsp_tests.blood) for complete exchanges,
RTP reception reports and reordering. Server applications supply their own
session policy and responses. No sockets, TLS, decoder or recorder are included.

Run [the example](example/main.blood) with `make example`. Expected output

```text
RTSP/1.0 200 OK (CSeq 3)
```

## Checks

For quick reruns, use `make test-cached TEST_DB="$HOME/.cache/rtsp.blood/tests"`.
Keep this database private to one trusted checkout at a stable path.
Blood can reuse passing results for unchanged tests.

`make check` runs type checking, lint, all tests and the example. `make outside`
checks the current commit in a separate project. After a release, `make installed`
installs the tagged dependency in an empty package cache and checks its output.

`make interop` runs an FFmpeg publisher on loopback. It compares the requests,
H.264 session description and interleaved RTP headers with an independent Python
reader, then checks that truncating the last message is detected. Requires Python
3.10+ and FFmpeg with libx264.

## Try another compiler

From the repository root, run the checks and [example](example/main.blood)
with a specific Blood executable. Use an absolute path to the unpacked compiler.

```sh
make compat BLOOD=/path/to/blood
```

The target prints the compiler version, ignores workspace toolchain pins for this
run and reruns the tests without cached verdicts.

## Related Blood libraries

- [onvif.blood](https://github.com/rvben/onvif.blood) Discover cameras, request stream URLs and control pan, tilt and zoom.
- [rtc.blood](https://github.com/rvben/rtc.blood) Send media over WebRTC with an experimental transport.
- [bitstream.blood](https://github.com/rvben/bitstream.blood) Read H.264 and H.265 picture headers for hardware decoding.
- [h264.blood](https://github.com/rvben/h264.blood) Decode progressive H.264 video into YCbCr planes in pure Blood.
- [vision.blood](https://github.com/rvben/vision.blood) Prepare images for detection, measure motion and track objects.
- [onnx.blood](https://github.com/rvben/onnx.blood) Run float32 models with an installed copy of ONNX Runtime.
- [mqtt.blood](https://github.com/rvben/mqtt.blood) Publish events and subscribe to commands over MQTT 3.1.1.

## License

[MIT](LICENSE).
