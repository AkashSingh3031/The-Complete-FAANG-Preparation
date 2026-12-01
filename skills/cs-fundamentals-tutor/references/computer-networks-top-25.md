# Computer Networks: Top 25 interview questions

Generated from the repository's notes by `scripts/sync_skill_assets.py`. Each question has a model
answer and the signals that separate a strong answer from a weak one. Ask them roughly in order:
they run from beginner to experienced.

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
