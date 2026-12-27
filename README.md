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

`make check` runs type checking, lint, tests and the example. `make outside`
checks the current commit in a separate project. After a release, `make installed`
installs the tagged dependency in an empty package cache and checks its output.

## License

[MIT](LICENSE).
