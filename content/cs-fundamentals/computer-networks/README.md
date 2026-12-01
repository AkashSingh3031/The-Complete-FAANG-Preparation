# Computer Networks

Networking questions test whether you can trace a request from a browser to a server and back, and explain what each protocol on the way is responsible for. For SDE-1/SDE-2 roles expect the layered models, TCP vs UDP, the TCP handshake, DNS, HTTP and HTTPS. Senior rounds go into congestion control, HTTP/2 and HTTP/3 trade-offs, load balancing and how you would debug a slow or failing connection.

**How to use this page:** *Beginner* - read sections 1 to 4 and questions 1 to 9. *Intermediate* - add sections 5 to 9 (congestion control, HTTP, TLS, addressing, ARP and DHCP) and questions 10 to 20. *Experienced* - focus on sections 5, 6 and 10 and questions 21 to 25, and practise explaining each trade-off aloud.

## Contents

1. [Layered models: OSI and TCP/IP](#1-layered-models-osi-and-tcpip)
2. [What happens when you type a URL](#2-what-happens-when-you-type-a-url)
3. [DNS resolution](#3-dns-resolution)
4. [TCP and UDP](#4-tcp-and-udp)
5. [Flow control and congestion control](#5-flow-control-and-congestion-control)
6. [HTTP and its versions](#6-http-and-its-versions)
7. [HTTPS and the TLS handshake](#7-https-and-the-tls-handshake)
8. [IP addressing, subnetting, CIDR and NAT](#8-ip-addressing-subnetting-cidr-and-nat)
9. [ARP, DHCP and routing](#9-arp-dhcp-and-routing)
10. [Load balancers, WebSockets and CDNs](#10-load-balancers-websockets-and-cdns)
11. [Top 25 Interview Questions](#top-25-interview-questions)
12. [Further reading in this folder](#further-reading-in-this-folder)

## 1. Layered models: OSI and TCP/IP

Networking is split into layers so that each layer solves one problem and relies only on the layer below it. On the sender, each layer adds its own header to the data from the layer above (**encapsulation**); the receiver removes them in reverse order.

| Layer | OSI name | Responsibility | Data unit | Examples |
| --- | --- | --- | --- | --- |
| 7 | Application | Services used directly by programs | Data | HTTP, DNS, SMTP, FTP |
| 6 | Presentation | Data format, encoding, encryption, compression | Data | Character encodings, serialization formats |
| 5 | Session | Opening, managing and closing dialogues | Data | Session management in RPC systems |
| 4 | Transport | Process-to-process delivery, identified by ports | Segment (TCP), datagram (UDP) | TCP, UDP |
| 3 | Network | Host-to-host delivery across networks, logical addressing, routing | Packet | IP, ICMP; routers |
| 2 | Data link | Delivery between directly connected nodes, physical addressing | Frame | Ethernet, Wi-Fi; switches |
| 1 | Physical | Transmitting raw bits over a medium | Bits | Cables, radio, hubs, repeaters |

The OSI model is a reference model for teaching and discussion. The Internet actually runs on the TCP/IP model, which has fewer layers.

| TCP/IP layer | Corresponding OSI layers | Protocols |
| --- | --- | --- |
| Application | Application, Presentation, Session (7, 6, 5) | HTTP, DNS, SMTP, SSH; TLS sits between the application and transport |
| Transport | Transport (4) | TCP, UDP |
| Internet | Network (3) | IPv4, IPv6, ICMP |
| Link (network access) | Data link, Physical (2, 1) | Ethernet, Wi-Fi, ARP |

Some protocols do not fit a single OSI layer cleanly. TLS and ARP are the usual examples, so say where they operate rather than insisting on one layer number.

## 2. What happens when you type a URL

This is the most common networking question because it touches every layer. For `https://www.example.com/index.html`:

```mermaid
flowchart TD
    A["Browser parses the URL: scheme, host, port, path"] --> B{"IP address cached"}
    B -->|"no"| C["DNS resolution of the host name"]
    B -->|"yes"| D["TCP three-way handshake to port 443"]
    C --> D
    D --> E["TLS handshake: verify certificate, agree on keys"]
    E --> F["Browser sends HTTP request"]
    F --> G["Load balancer forwards to an application server"]
    G --> H["Server builds response, possibly using cache and database"]
    H --> I["HTTP response returns: status, headers, body"]
    I --> J["Browser parses HTML and fetches CSS, scripts and images"]
    J --> K["Browser renders the page"]
```

Details worth mentioning as you walk through it:

- The browser checks its own caches first: a cached copy of the resource may make the request unnecessary.
- To send the first packet, the host needs the MAC address of its default gateway, which it obtains with ARP. The packet then crosses routers hop by hop, and NAT rewrites the source address when leaving a private network.
- With HTTP/3 the TCP and TLS steps are replaced by a single QUIC handshake over UDP.
- Sub-resources may be served by a CDN edge instead of the origin server.
- Connections are kept open and reused for later requests.

## 3. DNS resolution

The Domain Name System maps names such as `www.example.com` to IP addresses. It is a distributed, hierarchical database: root servers know the servers for each top-level domain (TLD), TLD servers know the authoritative servers for each domain, and authoritative servers hold the actual records.

```mermaid
sequenceDiagram
    participant C as Client
    participant R as Recursive resolver
    participant Root as Root server
    participant TLD as TLD server for com
    participant Auth as Authoritative server
    C->>R: Where is www.example.com
    R->>Root: Where is www.example.com
    Root-->>R: Ask the com TLD servers
    R->>TLD: Where is www.example.com
    TLD-->>R: Ask the example.com name servers
    R->>Auth: Where is www.example.com
    Auth-->>R: A record with the IP address and a TTL
    R-->>C: IP address, cached until the TTL expires
```

- The client asks a **recursive resolver** (run by the ISP, the organisation or a public provider), which does the work on the client's behalf. The resolver's queries to root, TLD and authoritative servers are **iterative**: each answer is a referral to the next server.
- **Caching** happens at every level: browser, operating system and resolver. Each record carries a **TTL** that says how long it may be cached. A low TTL allows quick changes at the cost of more queries.
- DNS normally uses UDP port 53 and falls back to TCP for responses too large for one datagram and for zone transfers.

Common record types: `A` (name to IPv4 address), `AAAA` (name to IPv6 address), `CNAME` (alias to another name), `MX` (mail servers for a domain), `NS` (authoritative name servers), `TXT` (free text, used for domain verification and mail policies) and `PTR` (reverse lookup, address to name).

## 4. TCP and UDP

Both are transport protocols that deliver data between **ports** on two hosts. A TCP connection is identified by the four values source IP, source port, destination IP and destination port.

| Aspect | TCP | UDP |
| --- | --- | --- |
| Connection | Connection-oriented, handshake before data | Connectionless |
| Reliability | Acknowledgements and retransmission | None; the application must handle loss if it matters |
| Ordering | Delivers bytes in order | No ordering guarantee |
| Data model | Byte stream with no message boundaries | Individual datagrams, boundaries preserved |
| Flow and congestion control | Yes | No |
| Header | At least 20 bytes | 8 bytes |
| Typical uses | Web, email, file transfer, database connections | DNS queries, live voice and video, games, QUIC |

Choose UDP when timeliness matters more than completeness (a late audio packet is useless), when the exchange is a single small request and reply, or when the application implements its own reliability, as QUIC does.

### Three-way handshake

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    Note over S: Listening on a port
    C->>S: SYN, seq = x
    S->>C: SYN and ACK, seq = y, ack = x + 1
    C->>S: ACK, ack = y + 1
    Note over C,S: Connection established, data can flow both ways
```

The handshake lets each side choose an initial sequence number and have it acknowledged by the other. Two messages are not enough: the server would not know that the client received its sequence number, and a delayed duplicate SYN from an old connection could open a connection the client never wanted.

### Connection teardown

Each direction of a TCP connection is closed separately, which is why closing takes four segments.

```mermaid
sequenceDiagram
    participant A as Active closer
    participant B as Passive closer
    A->>B: FIN
    B->>A: ACK
    Note over B: May still send remaining data
    B->>A: FIN
    A->>B: ACK
    Note over A: Waits in TIME_WAIT before fully closing
```

The side that closes first waits in the **TIME_WAIT** state for twice the maximum segment lifetime. This lets it resend the final ACK if the other side's FIN is retransmitted, and ensures that stray segments from this connection expire before the same address and port pair is reused.

### How TCP achieves reliability

- **Sequence numbers** on every byte, so the receiver can order data and discard duplicates.
- **Cumulative acknowledgements** that tell the sender the next byte expected.
- **Retransmission** when an acknowledgement does not arrive before a timer expires, or when three duplicate ACKs indicate a lost segment (fast retransmit).
- A **checksum** to detect corrupted segments.

Reference: [RFC 9293, Transmission Control Protocol](https://datatracker.ietf.org/doc/html/rfc9293).

## 5. Flow control and congestion control

These solve different problems and are often confused.

| Aspect | Flow control | Congestion control |
| --- | --- | --- |
| Protects | The receiver from being overrun | The network from being overloaded |
| Signal | Receive window advertised by the receiver in every ACK | Packet loss or delay inferred by the sender |
| Variable | `rwnd` (receive window) | `cwnd` (congestion window) |
| Scope | End to end between the two hosts | The path between them, shared with other flows |

The sender may have at most `min(rwnd, cwnd)` bytes of unacknowledged data outstanding. Flow control uses a **sliding window**: as the receiving application reads data, the window opens and the sender may send more.

Classic TCP congestion control has these phases:

- **Slow start** - `cwnd` starts small and roughly doubles every round trip until it reaches the slow-start threshold `ssthresh`.
- **Congestion avoidance** - `cwnd` grows by about one segment per round trip (additive increase).
- **Fast retransmit and fast recovery** - on three duplicate ACKs the lost segment is resent immediately, `ssthresh` is set to about half of `cwnd`, and sending continues from the reduced window (multiplicative decrease).
- **Timeout** - a retransmission timeout is treated as severe congestion: `ssthresh` is set to about half of the current window, `cwnd` is reset to its minimum and slow start begins again.

```mermaid
stateDiagram-v2
    [*] --> SlowStart
    SlowStart --> CongestionAvoidance: cwnd reaches ssthresh
    SlowStart --> FastRecovery: three duplicate ACKs
    CongestionAvoidance --> FastRecovery: three duplicate ACKs
    FastRecovery --> CongestionAvoidance: new data acknowledged
    CongestionAvoidance --> SlowStart: timeout
    FastRecovery --> SlowStart: timeout
```

This pattern is called AIMD (additive increase, multiplicative decrease). Newer algorithms such as CUBIC and BBR change how the window grows or how congestion is detected, but the goal is the same: use the available capacity without collapsing the network.

## 6. HTTP and its versions

HTTP is a request-response application protocol. A request has a method, a target, headers and an optional body; a response has a status code, headers and an optional body. HTTP is **stateless**: each request is independent, so state such as a login is carried by cookies or tokens sent with every request.

**Methods.** `GET` reads, `POST` creates or triggers processing, `PUT` replaces a resource, `PATCH` partially updates it, `DELETE` removes it. A method is **safe** if it does not change server state (`GET`, `HEAD`) and **idempotent** if repeating it has the same effect as doing it once (`GET`, `PUT`, `DELETE`, but not `POST`). Idempotency decides whether a client can retry safely.

**Status code classes.** `1xx` informational, `2xx` success (`200 OK`, `201 Created`, `204 No Content`), `3xx` redirection (`301 Moved Permanently`, `304 Not Modified`), `4xx` client error (`400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`, `429 Too Many Requests`), `5xx` server error (`500 Internal Server Error`, `502 Bad Gateway`, `503 Service Unavailable`, `504 Gateway Timeout`).

| Aspect | HTTP/1.1 | HTTP/2 | HTTP/3 |
| --- | --- | --- | --- |
| Transport | TCP | TCP | QUIC over UDP |
| Format | Text | Binary frames | Binary frames |
| Concurrency | One request at a time per connection; browsers open several connections | Many streams multiplexed on one connection | Many streams multiplexed on one connection |
| Header compression | None | HPACK | QPACK |
| Head-of-line blocking | At the application level: a slow response blocks those behind it | Removed at the HTTP level, remains at the TCP level: one lost packet stalls all streams | Removed: loss on one stream does not stall the others |
| Encryption | Optional | Optional in the specification, required by browsers | Always, TLS 1.3 is built into QUIC |
| Connection setup | TCP handshake, then TLS | TCP handshake, then TLS | Combined transport and TLS handshake |

HTTP/3 also supports **connection migration**: a QUIC connection is identified by a connection ID rather than by the address and port pair, so it can survive a switch from Wi-Fi to mobile data.

References: [RFC 9110, HTTP Semantics](https://datatracker.ietf.org/doc/html/rfc9110) and [MDN, HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP).

## 7. HTTPS and the TLS handshake

HTTPS is HTTP sent over TLS. TLS provides three guarantees:

- **Confidentiality** - data is encrypted, so an eavesdropper cannot read it.
- **Integrity** - any modification in transit is detected.
- **Authentication** - the client verifies it is talking to the genuine server through its certificate.

TLS uses both kinds of cryptography. **Asymmetric** cryptography (a public and private key pair) is used during the handshake to authenticate the server and agree on a shared secret. **Symmetric** cryptography (one shared key) then encrypts the actual data, because it is much faster.

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: ClientHello with supported cipher suites and key share
    S->>C: ServerHello with chosen cipher suite and key share
    Note over C,S: Both derive handshake keys. Later messages are encrypted.
    S->>C: Certificate
    S->>C: CertificateVerify, a signature made with the private key
    S->>C: Finished
    Note over C: Validates the certificate chain and the signature
    C->>S: Finished
    Note over C,S: Application data encrypted with symmetric session keys
```

The diagram shows TLS 1.3, which completes in one round trip. TLS 1.2 needs two.

**Certificate validation.** The client checks that the certificate is signed by a chain leading to a certificate authority it already trusts, that the name in the certificate matches the host it asked for, that the current date is within the validity period, and that the certificate has not been revoked. The `CertificateVerify` signature proves the server holds the private key matching the certificate.

**Forward secrecy.** TLS 1.3 always uses an ephemeral Diffie-Hellman key exchange. Session keys are derived from temporary values that are discarded, so recording traffic today and stealing the server's private key later does not allow decryption.

Reference: [RFC 8446, TLS 1.3](https://datatracker.ietf.org/doc/html/rfc8446).

## 8. IP addressing, subnetting, CIDR and NAT

An **IPv4** address is 32 bits, written as four decimal numbers (`192.168.10.77`). An **IPv6** address is 128 bits, written in hexadecimal groups. An address has a **network part** and a **host part**; the **subnet mask** or **prefix length** says where the split is.

**CIDR** notation writes the prefix length after a slash: `192.168.10.0/24` means the first 24 bits identify the network. A prefix of length `n` contains `2^(32 - n)` addresses. In a normal subnet the first address is the network address and the last is the broadcast address, so `2^(32 - n) - 2` are usable for hosts.

| Prefix | Subnet mask | Addresses | Usable hosts |
| --- | --- | --- | --- |
| /24 | 255.255.255.0 | 256 | 254 |
| /25 | 255.255.255.128 | 128 | 126 |
| /26 | 255.255.255.192 | 64 | 62 |
| /27 | 255.255.255.224 | 32 | 30 |
| /28 | 255.255.255.240 | 16 | 14 |
| /30 | 255.255.255.252 | 4 | 2 |

**Worked example.** Which subnet does `192.168.10.77/26` belong to?

- A /26 has blocks of 64 addresses, so the subnets of `192.168.10.0/24` start at `.0`, `.64`, `.128` and `.192`.
- 77 falls in the block starting at 64, so the network address is `192.168.10.64`.
- The broadcast address is `192.168.10.127` and usable hosts are `192.168.10.65` to `192.168.10.126`.

**Private address ranges** (not routable on the public Internet): `10.0.0.0/8`, `172.16.0.0/12` and `192.168.0.0/16`. `127.0.0.0/8` is loopback.

### NAT

Network address translation lets many devices with private addresses share one public address. The common form, port address translation, rewrites the source IP and port of outgoing packets and remembers the mapping so that replies can be translated back.

```mermaid
flowchart LR
    H1["Host 192.168.1.10 port 50000"] --> NAT["NAT router with public IP 203.0.113.5"]
    H2["Host 192.168.1.11 port 50000"] --> NAT
    NAT -->|"source rewritten to 203.0.113.5 port 40001"| S["Internet server"]
    NAT -->|"source rewritten to 203.0.113.5 port 40002"| S
```

NAT conserves IPv4 addresses and hides internal addressing. Its drawbacks are that it breaks the end-to-end model: hosts behind NAT cannot receive unsolicited inbound connections without port forwarding or traversal techniques, which complicates peer-to-peer applications.

## 9. ARP, DHCP and routing

**ARP (Address Resolution Protocol)** finds the MAC address for an IPv4 address on the local network. The sender broadcasts "who has this IP address"; the owner replies directly with its MAC address, and the result is kept in an ARP cache. If the destination is on another network, the host uses ARP to find the MAC address of its **default gateway** and sends the frame there. The IP addresses in a packet stay the same from end to end (apart from NAT), while the MAC addresses change at every hop.

**DHCP (Dynamic Host Configuration Protocol)** configures a host automatically when it joins a network. The exchange has four messages, often remembered as DORA:

1. **Discover** - the client broadcasts a request for configuration.
2. **Offer** - a server offers an address.
3. **Request** - the client requests the offered address.
4. **Acknowledge** - the server confirms.

The client receives an IP address, subnet mask, default gateway, DNS servers and a **lease time** after which the address must be renewed.

**Routing.** A router forwards each packet by looking up the destination address in its routing table and choosing the entry with the **longest matching prefix**; a **default route** catches everything else. Each router decrements the packet's TTL (hop limit) and discards the packet when it reaches zero, which stops loops and is what `traceroute` uses to discover the path. Routing tables are built by routing protocols: interior protocols such as OSPF (link state) and RIP (distance vector) work within one organisation's network, and BGP (path vector) exchanges routes between the autonomous systems that make up the Internet.

| Aspect | Switch | Router |
| --- | --- | --- |
| Layer | Data link (2) | Network (3) |
| Forwards based on | MAC address | IP address |
| Connects | Devices within one network | Different networks |
| Table | MAC address table, learned from traffic | Routing table, configured or learned from routing protocols |
| Broadcasts | Forwards them within the network | Does not forward them between networks |

## 10. Load balancers, WebSockets and CDNs

### Load balancers

A load balancer spreads requests across several servers, removes unhealthy servers using **health checks**, and lets you add capacity without clients noticing.

| Aspect | Layer 4 load balancer | Layer 7 load balancer |
| --- | --- | --- |
| Decides using | IP addresses and ports | HTTP content: host, path, headers, cookies |
| Understands requests | No, it forwards connections | Yes, it parses each request |
| TLS | Usually passed through | Usually terminated at the balancer |
| Features | Fast, protocol-agnostic | Path-based routing, cookie-based stickiness, header rewriting, retries |
| Cost per connection | Lower | Higher |

Common algorithms: round robin, weighted round robin, least connections and hashing on a client attribute (useful for session affinity or cache locality). Sticky sessions keep a client on one server; keeping servers stateless and storing session data in a shared store is usually the better design.

### WebSockets

A WebSocket is a long-lived, full-duplex connection over a single TCP connection. It starts as an HTTP request with an `Upgrade: websocket` header; the server answers `101 Switching Protocols`, and from then on either side can send messages at any time.

| Aspect | Long polling | Server-Sent Events | WebSocket |
| --- | --- | --- | --- |
| Direction | Server to client, one response per request | Server to client only | Both directions |
| Connection | Reopened after every response | One long-lived HTTP response | One long-lived upgraded connection |
| Overhead per message | Full HTTP request and response | Small | Small frame header |
| Good for | Occasional updates, maximum compatibility | Feeds and notifications | Chat, collaboration, games |

Because WebSocket connections are long-lived and stateful, they need care at scale: load balancers must support the upgrade, and a message for a user must be routed to whichever server holds that user's connection, usually through a publish-subscribe system.

### CDNs

A content delivery network is a set of **edge servers** placed close to users that cache content from an **origin** server.

- A user's request is directed to a nearby edge, typically through DNS or anycast routing.
- On a **cache hit** the edge answers directly. On a **cache miss** it fetches from the origin, stores the response and then serves it.
- How long content stays cached is controlled by headers such as `Cache-Control`; content can also be removed explicitly (invalidation or purge).
- Benefits: lower latency, less load on the origin and better resilience to traffic spikes.
- Best suited to static assets such as images, scripts, stylesheets and video segments. Versioned file names make long cache lifetimes safe.

## Top 25 Interview Questions

**1. What are the layers of the OSI model and what does each do?**

From top to bottom: Application (services for programs), Presentation (format and encryption), Session (dialogue management), Transport (process-to-process delivery with ports), Network (addressing and routing between networks), Data link (delivery between adjacent nodes using MAC addresses) and Physical (bits on the medium). Each layer uses the service of the layer below and adds its own header.

*Strong answer signals:* Gives a protocol or device for the main layers and explains encapsulation, rather than reciting names from a mnemonic.

**2. How does the TCP/IP model differ from the OSI model?**

TCP/IP has four layers: Application, Transport, Internet and Link. Its application layer covers the top three OSI layers, and its link layer covers the bottom two. OSI is a reference model; TCP/IP describes the protocols actually used on the Internet.

*Strong answer signals:* Maps the layers correctly and acknowledges that protocols such as TLS and ARP do not fit one OSI layer neatly.

**3. What is the difference between TCP and UDP, and when would you use UDP?**

TCP is connection-oriented and provides reliable, ordered delivery of a byte stream with flow and congestion control. UDP is connectionless and sends independent datagrams with no delivery or ordering guarantee and a smaller header. UDP fits small request-reply exchanges such as DNS, real-time media where late data is useless, and protocols that build their own reliability such as QUIC.

*Strong answer signals:* Justifies the choice from application requirements and knows TCP is a byte stream without message boundaries.

**4. What is the difference between a MAC address and an IP address?**

A MAC address identifies a network interface on its local link and is used at the data link layer. An IP address is a logical address used at the network layer to route packets between networks, and it changes when a device moves to another network. As a packet crosses the Internet its IP addresses stay the same while the frame's MAC addresses are rewritten at each hop.

*Strong answer signals:* Explains why both are needed and what changes hop by hop.

**5. What is DNS and how does a name get resolved?**

DNS translates host names to IP addresses. The client asks a recursive resolver, which, unless it has a cached answer, queries a root server, then the TLD server, then the domain's authoritative server, following referrals. The answer is cached at each level for the record's TTL.

*Strong answer signals:* Distinguishes the recursive resolver from authoritative servers, mentions caching and TTL, and knows the main record types.

**6. What happens when you type a URL into a browser and press Enter?**

The browser parses the URL and checks its caches. It resolves the host name through DNS, opens a TCP connection, performs a TLS handshake for HTTPS and sends the HTTP request. The request typically passes through a load balancer to an application server, which returns a response. The browser parses the HTML, requests sub-resources and renders the page.

*Strong answer signals:* Gives an ordered walk through the layers, mentions caching and connection reuse, and can go deeper on any step when asked.

**7. Explain the TCP three-way handshake. Why three steps?**

The client sends SYN with its initial sequence number, the server replies with SYN-ACK carrying its own sequence number and acknowledging the client's, and the client sends an ACK. Three messages are the minimum for both sides to have their sequence numbers acknowledged. With only two, the server could not confirm that the client received its sequence number, and an old duplicate SYN could create an unwanted connection.

*Strong answer signals:* Explains the purpose (synchronising sequence numbers in both directions), not just the packet names.

**8. How is a TCP connection closed, and what is TIME_WAIT?**

Each direction is closed independently: one side sends FIN and receives an ACK, then the other side sends its FIN and receives an ACK. The side that closed first stays in TIME_WAIT for twice the maximum segment lifetime so it can re-acknowledge a retransmitted FIN and so old segments expire before the same connection identifiers are reused.

*Strong answer signals:* Knows why there are four segments (half-close) and gives both reasons for TIME_WAIT.

**9. How does TCP provide reliable delivery?**

Every byte has a sequence number and the receiver sends cumulative acknowledgements. The sender retransmits when a timer expires or when it receives three duplicate ACKs. A checksum detects corruption, and sequence numbers let the receiver reorder segments and drop duplicates.

*Strong answer signals:* Mentions both retransmission triggers and separates reliability from flow and congestion control.

**10. What is the difference between flow control and congestion control?**

Flow control prevents the sender from overwhelming the receiver; the receiver advertises a window based on its free buffer space. Congestion control prevents the sender from overloading the network; the sender maintains a congestion window that it adjusts from signs of loss or delay. The amount of unacknowledged data is limited by the smaller of the two windows.

*Strong answer signals:* States who sets each window and that the effective window is the minimum of both.

**11. Explain slow start, congestion avoidance and fast retransmit.**

In slow start the congestion window grows exponentially from a small value until it reaches a threshold. In congestion avoidance it grows linearly. Three duplicate ACKs trigger fast retransmit of the missing segment and the window is roughly halved; a timeout is treated more severely and the window is reset to its minimum, followed by slow start again.

*Strong answer signals:* Describes AIMD, explains why duplicate ACKs and timeouts are treated differently, and is aware that modern stacks use other algorithms such as CUBIC or BBR.

**12. What do idempotent and safe mean for HTTP methods?**

A safe method does not modify server state; `GET` and `HEAD` are safe. An idempotent method has the same effect whether it is sent once or several times; `GET`, `PUT` and `DELETE` are idempotent, `POST` is not. Idempotency matters because clients and proxies can retry idempotent requests after a failure without causing duplicate effects.

*Strong answer signals:* Connects idempotency to retries and explains how to make a `POST` safe to retry, for example with an idempotency key.

**13. HTTP is stateless. How do websites keep you logged in?**

The server issues a session identifier or a signed token after login. The browser sends it with every request, usually in a cookie, and the server uses it to find the session or validate the token. Session data is either stored on the server side in a shared store or carried inside the token itself.

*Strong answer signals:* Compares server-side sessions with self-contained tokens and mentions cookie protections such as `HttpOnly` and `Secure`.

**14. Compare HTTP/1.1, HTTP/2 and HTTP/3.**

HTTP/1.1 is text-based and handles one request at a time per connection, so browsers open several connections. HTTP/2 uses binary framing to multiplex many streams over one TCP connection and compresses headers, but a lost TCP packet still stalls every stream. HTTP/3 runs over QUIC on UDP, where streams are independent, encryption is built in, and connection setup takes fewer round trips.

*Strong answer signals:* Explains head-of-line blocking at both the HTTP and TCP levels and why moving to QUIC was needed to remove it.

**15. How does HTTPS work?**

HTTPS runs HTTP over TLS. During the TLS handshake the client and server agree on a cipher suite, the server proves its identity with a certificate, and both sides derive shared session keys through a key exchange. After that, all HTTP data is encrypted and integrity-protected with symmetric keys.

*Strong answer signals:* Names the three guarantees (confidentiality, integrity, authentication) and explains how the certificate is validated.

**16. Why does TLS use both symmetric and asymmetric encryption?**

Asymmetric cryptography solves key distribution and authentication: it lets two parties who have never met agree on a secret and lets the server prove its identity. It is too slow for bulk data. Symmetric encryption is fast, so the handshake uses asymmetric operations only to establish a symmetric session key, which then protects the traffic.

*Strong answer signals:* Explains the role of each, and mentions ephemeral key exchange and forward secrecy.

**17. How many hosts fit in a /26 network, and what are its subnet mask and address range?**

A /26 leaves 6 host bits, giving 64 addresses and 62 usable hosts after removing the network and broadcast addresses. The mask is 255.255.255.192. For example, `192.168.10.64/26` has usable hosts `.65` to `.126` and broadcast address `.127`.

*Strong answer signals:* Computes from the number of host bits and can find the network address for an arbitrary host address.

**18. What are private IP addresses and how does NAT work?**

Private ranges (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`) are reserved for internal use and are not routed on the public Internet. A NAT device rewrites the source address and port of outgoing packets to its public address, records the mapping, and reverses it for replies. This lets many hosts share one public address.

*Strong answer signals:* Explains the translation table keyed by port and names a drawback, such as difficulty accepting inbound connections.

**19. What do ARP and DHCP do?**

ARP resolves an IPv4 address to a MAC address on the local network using a broadcast request and a direct reply, and caches the result. DHCP assigns a host its IP address, subnet mask, default gateway and DNS servers through the Discover, Offer, Request, Acknowledge exchange, with a lease that must be renewed.

*Strong answer signals:* Knows that for a remote destination the host resolves the gateway's MAC address, and why DHCP discovery has to be a broadcast.

**20. What is the difference between a switch and a router, and how does a router choose where to send a packet?**

A switch forwards frames within one network using MAC addresses it has learned. A router forwards packets between networks using IP addresses. A router picks the routing-table entry with the longest prefix matching the destination, falling back to the default route.

*Strong answer signals:* Mentions longest-prefix match and TTL, and can name interior and exterior routing protocols.

**21. What is the difference between a layer 4 and a layer 7 load balancer?**

A layer 4 balancer routes by IP address and port without inspecting content, so it is fast and works for any TCP or UDP protocol. A layer 7 balancer parses HTTP and can route by host, path, header or cookie, terminate TLS, and apply retries and rewrites, at higher processing cost.

*Strong answer signals:* Chooses between them for a given scenario and mentions health checks and session affinity.

**22. When would you use WebSockets instead of polling or Server-Sent Events?**

Use WebSockets when both client and server need to send messages at any time with low latency, as in chat or collaborative editing. Server-Sent Events are simpler when updates flow only from server to client. Polling is acceptable for infrequent updates. WebSockets hold a connection open per client, which affects load balancing and scaling.

*Strong answer signals:* Describes the upgrade handshake and the operational cost of many long-lived stateful connections.

**23. What is a CDN and how does it speed up a site?**

A CDN caches content on edge servers near users. Requests are routed to a nearby edge, which serves cached content directly or fetches it from the origin on a miss. This cuts round-trip distance, reduces origin load and absorbs traffic spikes.

*Strong answer signals:* Covers cache control and invalidation, and separates what is cacheable from what is not.

**24. What is head-of-line blocking?**

It is when the item at the front of a queue delays everything behind it. In HTTP/1.1 a slow response blocks later requests on the same connection. HTTP/2 multiplexing removes that, but because all streams share one TCP connection, a lost packet delays all of them until it is retransmitted. QUIC gives each stream independent delivery, so loss affects only the stream it belongs to.

*Strong answer signals:* Identifies the layer at which the blocking occurs in each HTTP version.

**25. A user reports that your service is unreachable or slow. How do you troubleshoot?**

Work through the layers and narrow the scope. Check whether the problem affects everyone or one region or client. Verify DNS resolution, then basic reachability and the path (`ping`, `traceroute`), then whether the port accepts connections and the TLS handshake succeeds, then the HTTP response and its timing. On the server side, check load balancer health checks, error rates, latency of dependencies and resource saturation.

*Strong answer signals:* Follows a systematic order, separates network problems from application problems, and names the tool used at each step.

## Further reading in this folder

- [Computer networking notes (PDF)](computer-networking-notes.pdf) - longer course-style notes
- [Computer networks tutorial (PDF)](cn-tutorialspoint.pdf) - reference tutorial covering topologies, layers and protocols

Related pages: [Operating systems](../operating-systems/README.md), [DBMS and SQL](../dbms-and-sql/README.md), [OOP and concurrency](../oops-and-concurrency/README.md).
