# Case Study: Video Streaming Platform (like YouTube)

> This is an interview-style reference design for a video sharing and streaming platform like YouTube. It is not a description of how any real company's system works. Every scale number below is an assumption chosen for the exercise.

Related reading: [trade-off matrices](../trade-off-matrices.md) for caching, asynchronous communication and storage families.

## 1. Problem statement and clarifying questions

Design a platform where creators upload videos and viewers watch them on demand, on any device and network, with smooth playback.

Questions to ask before designing:

- On-demand only, or live streaming too? (Live changes the latency budget and the pipeline.)
- What are the maximum file size and duration for an upload?
- Which resolutions and devices must be supported?
- How soon after upload must a video be watchable?
- Are search, recommendations, comments and monetisation in scope?
- Global audience or one region? That decides how much the design leans on a CDN.

## 2. Requirements

### Functional

- Upload a video file of up to 10 GB, with resume after a network failure.
- Process the upload into multiple resolutions and bitrates.
- Stream a video with adaptive quality, seeking and resume from the last position.
- Show video metadata: title, description, thumbnail, view count.
- Creator can see processing status and delete a video.

### Non-functional

- Playback start time under 2 seconds at p95. Rebuffering under 1 percent of watch time.
- Availability of playback: 99.99 percent. Upload and processing may degrade first.
- Durability: an accepted upload is never lost (eleven nines class object storage).
- Processing time: a 5-minute video is watchable at a low resolution within 2 minutes of upload completing.
- View counts are eventually consistent.

### Out of scope

- Live streaming, recommendations and search ranking, comments, ads, digital rights management licensing, copyright matching.

## 3. Back-of-the-envelope estimation

All inputs are assumptions for this exercise, not real company figures.

| Input (assumed) | Value |
|---|---|
| Daily active viewers | 100 million |
| Watch time per viewer per day | 50 minutes |
| Average delivered bitrate | 2.5 Mbps |
| Uploads per day | 500,000 |
| Average upload duration | 5 minutes (300 seconds) |
| Average source file size | 200 MB |
| Bitrate ladder (one codec) | 240p 0.4, 360p 0.8, 480p 1.5, 720p 3, 1080p 6 Mbps |
| Peak-to-average ratio for viewing | 2 |

Arithmetic:

- Upload rate: 500,000 / 86,400 = about 5.8 uploads per second.
- Source storage: 500,000 x 200 MB = 100 TB per day.
- Ladder sum: 0.4 + 0.8 + 1.5 + 3 + 6 = 11.7 Mbps. Per video: 11.7 Mbps x 300 s / 8 = about 439 MB of renditions.
- Rendition storage: 500,000 x 439 MB = about 220 TB per day.
- Total new storage: 100 + 220 = 320 TB per day = about 117 PB per year before replication.
- Watch seconds per day: 100,000,000 x 50 x 60 = 3 x 10^11 seconds.
- Average concurrent viewers: 3 x 10^11 / 86,400 = about 3.5 million.
- Average egress: 3,500,000 x 2.5 Mbps = about 8.7 Tbps. Peak = about 17 Tbps.
- Transcoding compute: 500,000 x 300 s = 1.5 x 10^8 seconds of video per day. If producing the full ladder costs 5 CPU-seconds per second of video, that is 7.5 x 10^8 CPU-seconds per day = about 8,700 cores busy on average.

What the numbers say: the read path is a bandwidth problem (terabits per second) that only a CDN can serve. The write path is a storage and batch-compute problem. Metadata traffic is small by comparison.

## 4. API design

```text
POST /v1/uploads
  body: { file_name, size_bytes, content_hash, title, description }
  201:  { upload_id, video_id, part_size, part_urls[] }     // pre-signed URLs to object storage

PUT  {part_url}                      // client uploads each part directly to object storage
POST /v1/uploads/{upload_id}/complete
  body: { parts: [{ part_number, etag }] }
  202:  { video_id, status: "PROCESSING" }

GET  /v1/videos/{video_id}           -> metadata, status, thumbnail URL
GET  /v1/videos/{video_id}/manifest  -> redirect to the CDN URL of the master manifest
POST /v1/videos/{video_id}/progress  body: { position_seconds }
POST /v1/videos/{video_id}/view-events   // batched playback beacons

CDN (static objects):
  /v/{video_id}/master.m3u8
  /v/{video_id}/{rendition}/playlist.m3u8
  /v/{video_id}/{rendition}/seg_{n}.m4s
```

Video bytes never pass through the application servers in either direction. Uploads go straight to object storage, playback comes straight from the CDN.

## 5. Data model and storage choice

| Data | Store | Key | Why |
|---|---|---|---|
| Video metadata | Relational, sharded by `video_id`, read through a cache | `video_id` | Small rows, read-heavy, needs secondary index by `channel_id` |
| Upload sessions | Relational or key-value with TTL | `upload_id` | Tracks parts for resume |
| Source files and renditions | Object storage with lifecycle tiers | `video_id/rendition/segment` | Immutable blobs at petabyte scale. Cheapest durable option |
| Processing jobs and task states | Relational (workflow state) | `job_id`, `task_id` | Needs transactions for task claiming and retries |
| View events | Event stream, aggregated into an analytics store | partition by `video_id` | High-volume append, tolerant of delay |
| View counters | Key-value counter updated from aggregates | `video_id` | Eventual consistency is acceptable |
| Watch progress | Key-value or wide-column | `(user_id, video_id)` | Simple overwrite by key, high write rate |

```text
video(video_id PK, channel_id, title, description, duration_s, status,
      visibility, created_at, manifest_path, thumbnail_path)
rendition(video_id, codec, height, bitrate_kbps, status, path)   PK(video_id, codec, height)
```

`status` moves through `UPLOADING -> PROCESSING -> READY`, with `FAILED` and `DELETED` as terminal states. A video becomes `READY` as soon as the lowest rendition is complete. Higher renditions are added to the manifest as they finish.

## 6. High-level architecture

```mermaid
flowchart TD
    Creator["Creator client"] --> API["API gateway"]
    Viewer["Viewer player"] --> API
    API --> UploadSvc["Upload service"]
    API --> MetaSvc["Metadata service"]
    MetaSvc --> MetaCache["Metadata cache"]
    MetaSvc --> MetaDB["Metadata DB"]
    Creator -->|"parts via pre-signed URLs"| SourceStore["Source object storage"]
    UploadSvc --> JobQ["Processing job queue"]
    JobQ --> Orchestrator["Pipeline orchestrator"]
    Orchestrator --> Splitter["Splitter"]
    Orchestrator --> Transcoders["Transcode worker pool"]
    Orchestrator --> Packager["Packager and manifest writer"]
    Splitter --> SourceStore
    Transcoders --> RenditionStore["Rendition object storage (origin)"]
    Packager --> RenditionStore
    Orchestrator --> MetaSvc
    Viewer -->|"manifests and segments"| CDN["CDN edge caches"]
    CDN --> MidTier["CDN regional caches"]
    MidTier --> RenditionStore
    Viewer --> Beacon["View event collector"]
    Beacon --> EventStream["Event stream"]
    EventStream --> Counters["View count aggregator"]
    Counters --> MetaDB
```

## 7. Key flow: upload and transcode

```mermaid
sequenceDiagram
    participant C as Creator client
    participant U as Upload service
    participant S as Object storage
    participant Q as Job queue
    participant O as Orchestrator
    participant W as Transcode workers
    participant M as Metadata service

    C->>U: Create upload with size and hash
    U->>M: Create video with status UPLOADING
    U-->>C: Upload id and pre-signed part URLs
    loop each part
        C->>S: PUT part
        S-->>C: Part etag
    end
    C->>U: Complete upload with part list
    U->>S: Assemble parts and verify hash
    U->>M: Set status PROCESSING
    U->>Q: Enqueue processing job
    U-->>C: 202 accepted
    Q->>O: Deliver job
    O->>W: Probe and split source into chunks
    par each chunk and rendition
        O->>W: Transcode chunk to rendition
        W->>S: Write encoded segments
        W-->>O: Task done
    end
    O->>S: Write playlists and master manifest
    O->>M: Set status READY with manifest path
    M-->>C: Processing complete notification
```

## 8. Deep dives

### 8.1 Resumable upload and the transcoding pipeline

Upload:

- The file is cut into parts (for example 8 MB). Each part is uploaded independently to a pre-signed URL and can be retried on its own. After a failure the client asks which parts exist and sends only the missing ones.
- The client sends a content hash up front. If the same creator already uploaded identical bytes, the upload can be skipped. The hash is verified after assembly to detect corruption.
- Completing the upload is idempotent on `upload_id`: a retried completion call does not enqueue a second job.

Pipeline:

| Stage | Work | Scaling note |
|---|---|---|
| Probe and validate | Read container and codec, reject corrupt or unsupported files | Cheap. Fails fast before spending compute |
| Split | Cut the source at keyframe boundaries into chunks of a few seconds | Enables parallel encoding of one video across many workers |
| Transcode | Encode every chunk into every rung of the ladder | Embarrassingly parallel: chunks x renditions tasks. CPU or GPU bound |
| Package | Produce streaming segments, per-rendition playlists and the master manifest | Segments must be aligned across renditions so the player can switch at any segment boundary |
| Post-process | Thumbnails, audio tracks, captions | Independent tasks, run in parallel |
| Publish | Mark renditions ready in metadata | Lowest rendition is published first |

The orchestrator models the job as a directed acyclic graph of tasks stored in a database. Workers pull tasks from a queue with at-least-once delivery. Each task writes to a deterministic output path derived from `(video_id, rendition, chunk_index)`, so a retried or duplicated task overwrites the same object and causes no harm. A task that fails repeatedly goes to a dead-letter queue and the job is marked `FAILED` with a reason the creator can see.

Why chunked parallel encoding matters: a one-hour video encoded serially at 5 CPU-seconds per second of video takes 5 hours on one core. Split into 4-second chunks and spread across the pool, wall-clock time approaches the time of the slowest chunk plus queueing. Priority queues let short videos and the lowest rendition go first, which is how the "watchable within 2 minutes" requirement is met without over-provisioning.

Popular videos can be re-encoded later with a slower, more efficient codec setting. Spending extra compute once saves egress on every later view, and it only pays off for videos that are watched many times.

### 8.2 Adaptive bitrate streaming

The player does not download one file. It fetches a manifest that lists renditions and the URL pattern of their segments, then requests segments of 2 to 6 seconds over plain HTTP, choosing a rendition for each segment.

- **Protocols:** HLS and MPEG-DASH are the two common manifest formats. Both can reference the same fragmented MP4 segments, so one set of files serves both.
- **Client-side adaptation:** the player estimates throughput from recent segment downloads and watches its buffer level. It picks the highest bitrate it expects to download faster than real time. A common policy combines both signals: be conservative when the buffer is low, step up when the buffer is healthy.
- **Fast start:** begin at a low rendition, with the first segments already cached at the edge, then ramp up. Start time matters more to viewers than initial sharpness.
- **Seeking:** segment boundaries start with a keyframe, so a seek maps to "fetch segment number floor(t / segment_duration)" with no server-side logic.
- **Why HTTP segments and not a streaming server:** segments are ordinary immutable files, so every CDN and browser cache can serve them, and the origin stays stateless.

Segment length is a trade-off. Shorter segments adapt faster and reduce start time but mean more requests and slightly worse compression. Longer segments are the reverse.

### 8.3 CDN and cache strategy

At 17 Tbps peak, the origin can never serve viewers directly. The design goal is a very high byte hit ratio at the edge.

- **Tiered caching:** edge caches near viewers, regional mid-tier caches behind them, object storage as origin. A miss at the edge is usually a hit at the mid-tier, which shields the origin.
- **Cache keys and lifetimes:** segments are immutable and named by content path, so they get a long TTL. Manifests for on-demand content are also stable once all renditions exist. While renditions are still being added the manifest gets a short TTL.
- **Popularity is heavy-tailed:** a small fraction of videos accounts for most watch time. Popular titles are pre-positioned at edges. The long tail is fetched on demand and may only ever live in the mid-tier.
- **Request routing:** DNS or anycast steers a viewer to a nearby healthy edge. The player retries a failed segment against an alternative CDN host listed in the manifest.
- **Access control:** private or paid videos use signed URLs or signed cookies with short expiry, verified at the edge without calling the origin.
- **Storage tiering at the origin:** renditions of videos not watched for months move to a colder storage class. Rarely used high-bitrate renditions of unwatched videos can be deleted and regenerated from the source if needed.

### 8.4 Counting views

Players send batched playback beacons to a collector, which appends to an event stream partitioned by `video_id`. A stream job deduplicates by `(session_id, video_id)`, applies validity rules (minimum watch time), aggregates per minute and increments counters. This is at-least-once delivery with idempotent aggregation, and the displayed count is allowed to lag. Writing a database row per view would put the view rate (millions of concurrent viewers) on the metadata database for no user-visible benefit.

## 9. Bottlenecks, failure modes and mitigations

| Failure or bottleneck | Effect | Mitigation |
|---|---|---|
| Transcode worker crash | Task incomplete | Queue visibility timeout re-delivers the task. Deterministic output paths make the retry idempotent |
| Poison video crashes encoders repeatedly | Wasted compute, blocked workers | Retry limit, dead-letter queue, per-task time limit, sandboxed decoding |
| Upload spike | Processing backlog | Queue absorbs the burst. Autoscale workers on queue depth. Prioritise low renditions and short videos |
| Viral video not yet at the edge | Thundering herd of misses to origin | Mid-tier cache with request coalescing so one origin fetch serves all waiting requests. Pre-warm on rising popularity |
| CDN provider or point-of-presence outage | Playback failures in an area | Multi-CDN with client and DNS failover. Health-based steering |
| Metadata database overload | Watch pages slow | Cache-aside with TTL, read replicas. The player can start from a cached manifest URL |
| Object storage regional outage | Origin unavailable for misses | Cross-region replication of renditions. Edge serves what it already holds |
| Hot counter row for a viral video | Write contention | Aggregate in the stream job and write one increment per interval |
| Storage growth of 117 PB per year | Cost | Lifecycle tiering, per-title encoding, dropping unused renditions |

## 10. Trade-offs and alternatives rejected

| Decision | Chosen | Alternative rejected | Reason |
|---|---|---|---|
| Upload path | Direct to object storage with pre-signed part URLs | Proxy bytes through application servers | Keeps 100 TB per day off the application tier and gives resumability for free |
| Processing trigger | Queue plus orchestrated task graph | Synchronous transcode in the upload request | Encoding takes minutes to hours and must survive worker failures |
| Encoding unit | Keyframe-aligned chunks in parallel | Whole-file encode per rendition | Wall-clock time and fault isolation: a failure costs one chunk, not the whole file |
| Delivery | HTTP segments with client-side adaptation via CDN | Stateful streaming servers with server-side adaptation | Stateless, cacheable everywhere, scales with the CDN |
| When to transcode | Eagerly on upload for the standard ladder | Just-in-time on first view | First viewer must not wait. Just-in-time is reasonable only for rare renditions |
| Metadata store | Sharded relational with a cache | Wide-column store | Modest write rate, need for secondary indexes and transactions on status changes |
| View counts | Stream aggregation, eventually consistent | Synchronous increment per view | Removes write load and hot rows. Exactness in real time is not required |
| Publish timing | Publish when the lowest rendition is ready | Wait for the full ladder | Meets the time-to-watchable requirement |

## 11. How the answer changes by level

| Level | Expected |
|---|---|
| Intermediate (SDE-2) | Separates upload, processing and playback paths. Uses object storage for video and a database for metadata. Knows that videos are transcoded to several resolutions and served through a CDN. Provides sensible APIs and a queue between upload and processing. |
| Senior (SDE-3) | Designs resumable multi-part upload direct to storage. Describes the pipeline as parallel chunk tasks with idempotent retries. Explains adaptive bitrate: manifest, aligned segments, client-side selection. Reasons about CDN cache keys, TTLs and origin shielding. Derives egress and storage from the estimates and uses them to justify the design. |
| Staff | Optimises cost across compute, storage and egress: per-title encoding, popularity-based re-encoding, storage tiering, multi-CDN traffic steering by cost and quality. Defines quality-of-experience SLOs (start time, rebuffer ratio) and how the system measures and reacts to them. Discusses pipeline evolution (adding a codec across an existing catalogue), regional placement and regulatory removal, and how live streaming would reuse or diverge from this design. |
