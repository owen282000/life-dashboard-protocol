# Changelog

The version of the specification, not of the apps. [spec/README.md](spec/README.md#versioning) says how it is numbered.

Each version lists the app versions it describes, then what was **Added** (minor), what was **Corrected** or **Clarified** (patch), and what changed in the schema and the vectors. Work that is merged and not released is under **Unreleased**.

## [Unreleased]

Nothing yet.

## [1.5.0] - 2026-12-31

A workout can say how long it was going, without its pauses. The apps this version describes are those of 1.4.0: neither sends the field yet.

### Added

- `exercise.active_duration_seconds`: how long a session was going, without its pauses. Optional and additive: `duration_seconds` keeps its meaning, with the pauses in it, and a session whose sender does not know its pauses goes out without the new field. No rule and no vector changes. Asked for in [life-dashboard-companion-app#316](https://github.com/owen282000/life-dashboard-companion-app/issues/316).

## [1.4.0] - 2026-12-14

A receiver orders payloads by their effective time, the earlier of the `timestamp` and its own clock when the request arrived, so that one payload from a phone with a wrong clock no longer decides what it holds. A body with the same name twice in one object is refused, two installs that take turns at one address are reported, and the checker compares only what a receiver keeps. No field is added and no payload of the apps changes: the Life Dashboard apps meet 1.4 as they are. [Rules added in 1.4](spec/README.md#rules-added-in-14) says what a 1.3 receiver adds, and why each rule fits a minor version.

### Added

- R41 and the terms arrival time and effective time: a receiver that orders payloads by time uses the earlier of a payload's `timestamp` and its own clock at arrival, and keeps that with what it stores and as the start of an install. A `timestamp` in the future is applied and logged. A security fix: one payload from 2099, late or replayed, was taken for a new install that began in 2099, and from then on nothing the phone sent counted. Receivers that order by time have to add it.
- R42 and S20: nothing is stored from a body in which an object has the same member name twice, at any level, and such a body gets `400`. A security fix: one parser keeps the first value and another the last, so a forwarder and the store behind it, or two receivers, read one signed body as two payloads. The apps never write one.
- R43: a receiver that recognises new installs says so, in its log or where it shows the address, when two installs keep sending to one address in turn. Each sync of one install replaced the day totals of the other without anyone seeing it.
- The term kind, for a field that names what a record is, such as a sleep `stage` or an exercise `type` (R4, R24).
- GOVERNANCE.md: what happens when the editor stops. Released versions stay, co-editors take over, and a fork that keeps the promises of 1.x may keep the name.
- A signed request with `openssl` and `curl` in README.md and [examples/curl](examples/curl/), checked in CI against the Python reference receiver.
- **Vectors**: 10 cases (95 in all): a payload and a deletion of the old install at the start of the new one, two installs that take turns, a `timestamp` in 2099, a reinstall with the clock in 2099, a clock set back before a late payload, buckets of an earlier install, a late whole bucket, a deleted record written again after the clock was set back, and a body with a name twice. Every request carries `clock`, the receiver's clock when it arrives, and the 19 cases marked `needs_clock` need it: `check_receiver.py --clock-header` sends it, and both reference receivers read it with `--test-clock`. `malformed.json` holds 428 bodies, with names that stand twice at every depth, and `senders.json` 70 requests. The vectors are at version 5.
- `vectors/SHA256SUMS`: the checksums of `check_receiver.py` and `payloads.json`, for a copy of the two in another repository. CI checks them.

### Changed

- R19: a new install is one whose first payload is later than the moment the payload with the highest `sequence` arrived, on the receiver's clock. Version 1.3 compared the two timestamps, and a late payload after the phone's clock was set back was taken for a new install.
- R25: between a tombstone and a payload of the same install `sequence` decides, and no time. After the phone's clock was set back, a record that was deleted and written again stayed deleted.
- R38: a payload with the same effective time as the start of the current install counts as one of an earlier install, and of two versions with the same effective time the one from the current install stays. iOS writes whole seconds, so the last payload of one install and the first of the next can carry the same `timestamp`.
- R17, R33 and R38: a window of buckets is ordered like a record and a day. A bucket with `complete` does not replace a window that came from a newer payload, and a bucket of an earlier install is not added to one.
- R32: `sequence` belongs to an install, and each install has an address of its own. R32 reads "each install" where it read "each phone".
- The cases of R29 and R39 are `must` cases, and so are `ios-body-measurements` and the five cases of a `sequence` that is none: 13 cases moved from `should`. At `must` such a case checks that nothing is stored; the exact `400` is checked from `should` on. A receiver that passed the `must` cases with a parser that takes `NaN` no longer does.
- The table of canonical exercise names (S19) is corrected in three places: `core_training` is a name of its own, `dance_inspired_training` counts toward nothing, and the names Android sends count toward their broader name too. [exercise-types.md](spec/exercise-types.md#what-130-had-differently) lists them. From 1.4.0 on the table is final.
- `check_receiver.py` compares only what the state command prints. A receiver that keeps fewer record types or fewer fields no longer fails a case or has to print values it does not keep. What it prints is compared as strictly as before: of every type it prints in any case, every record, day and bucket of the case by `uuid`, `date` or `bucket_start`, and no other, and every field it prints in any case with the case's value. Every case is judged once all states are in.
- Its result says what was compared, such as "records of 1 type, days of 1 type and buckets of 1 type, with 9 fields". A case with nothing of a type the receiver keeps passes on status only and is counted apart. A state command that prints no type at all, such as `{"hrv": {}}`, no longer gives "This receiver passes the MUST cases": the run says that nothing was compared and exits with `1`.
- `check_sender.py` checks for a name twice in one object (S20).
- Versioning says in one rule what a patch version may change: the same rules, written down better.

### Clarified

- A receiver may leave out fields it has no use for, as it may leave out record types (R4), and is held to the types and fields it keeps. It does not make up a value, and does not keep a field with another value than the rules give it. No new requirement.
- `security.md` says which of its sentences are requirements: only those with MUST, SHOULD or MAY and a rule number, which repeat the Conformance list.
- `pairing.md` no longer contradicts itself: a code without `v` is refused like one with another `v`, `sources` with values none of which the reader can send is refused while an unknown value next to a known one is skipped, a delivered test ping is not yet a confirmed pairing, and a receiver that uses `sequence` makes a code per phone.
- The pairing test vector uses a generic home address, `192.168.1.20`, and the link in it changes with that.
- MQTT, which the apps can also publish to, is named as what it is: not part of this protocol.

### Fixed

- The reference receivers follow R41 to R43: they keep the effective time with every record, day, bucket and tombstone, refuse a body with a name twice, and log a `timestamp` more than 10 minutes ahead and two installs that take turns at one address. CI also posts a few thousand random payloads with sequences that start again and clocks that are wrong to both, and they hold the same afterwards.
- The Python reference receiver runs on Python 3.9, the `python3` of macOS, and CI tests it there.

## [1.3.0] - 2026-12-05

The last release for a while, after a second outside review. It closes what that review found: a payload of an old install no longer overwrites newer data, every body gets an answer and is read the same way by both reference receivers, and the texts agree with each other. The Life Dashboard apps meet 1.3 as they are; [Requirements in a minor version](spec/README.md#requirements-in-a-minor-version) says why the new rules fit a minor version.

### Added

- R38: a receiver that lets `sequence` settle conflicts keeps the `timestamp` of the payload with every stored record and day, and a payload of an earlier install no longer replaces or deletes what came from a later payload. A security fix: after a new install, a late or replayed payload of the old install overwrote newer records and day totals. Receivers that use `sequence` have to add it.
- R39 and the wider R29: a lone surrogate, a number no double holds and nesting deeper than 64 levels are refused with `400`, and every request gets a response. A security fix: such a body made a receiver drop the connection, stop, or store a value no database reads. S10 and S18 say the same for senders (at most 32 levels).
- R40 and one grammar for every time in `payload.md`: RFC 3339 with `Z` or an offset and at most 9 digits in a fraction. Part of the R38 fix: receivers that read a `timestamp` differently order payloads differently.
- S19 and a normative table of canonical exercise names in `exercise-types.md`, for a sender with a `source` of its own.
- `method` on a bucket of `heart_rate_variability` (R28, S12, S17). No app sends it yet.
- "Requirements in a minor version": what a minor version may ask, with R27 named as a security fix of 1.2.
- **Vectors**: 34 cases for 1.3 (85 in all): a payload of an earlier install, fifteen forms of a time, a `sequence` that is none, bodies no parser may read differently, buckets of heart rate variability with `method`, and an exercise from another sender. `vectors/malformed.json` holds 412 bodies that no sender writes, each with the status a receiver answers.
- `check_sender.py` checks nesting (S18), canonical exercise names (S19), `method` on a bucket (S12), the grammar of a time and the range of `sequence`.

### Changed

- S4 and R31: `sequence` is a whole number from 0 to 2^53 - 1; anything else reads as missing. The schema bounds it.
- R32: `sequence` is kept per address, and each phone has an address of its own.
- S8, S13, R26: plain HTTP goes only to an address the user entered or confirmed as `http://` and should stay on a network the user confirmed. "The user's own network" is now "private address".
- One definition of conforming, in `spec/README.md`. A receiver may say it speaks the protocol only when the `must` cases pass on status and on stored state. The Node-RED flow and the n8n workflow are forwarders, and read a body as strictly as a receiver.
- The specification leads: an app that sends something else than the text says has a bug, unless the text is unclear or contradicts itself.
- `check_receiver.py` says whether a run checked status only or status and storage, and says that a receiver passes the MUST cases only after a run on status and storage. A request without a response fails its case.
- `check_sender.py` warns about plain `http://` to every address, also a private one.

### Fixed

- **Security: a payload of an earlier install no longer replaces newer data in the reference receivers** (R38). Both now keep the `timestamp` with every stored record and day and order such a payload by it.
- **Security: every body gets an answer from the reference receivers** (R39). The Python receiver closed the connection on a lone surrogate in a `uuid`, and the TypeScript receiver with `--store` stopped on a body nested ten thousand levels deep.
- The two reference receivers read a time and a `sequence` the same way: one grammar for a time, compared to the nanosecond.
- The schema's description named Protocol 1.0.
- `vectors/README.md` lists `ios-body-measurements`, and CI checks that every case has a row.
- The Node-RED example no longer points the phone at the editor's port and no longer shows health data in the Debug sidebar. The Docker examples publish the port on `127.0.0.1`.

## [1.2.0] - 2026-12-05

Opens the protocol to other senders and tightens it after an outside review. The Life Dashboard apps and receivers at the versions in [spec/README.md](spec/README.md#specification-and-app-versions) meet 1.2 as they are; a 1.1 receiver reads every 1.2 payload as before and conforms once it meets R25, R27 and R29 to R33 ([Rules added in 1.2](spec/README.md#rules-added-in-12)).

### Added

- `source` is open to other senders: `screen_time` is a Screen Time payload, every other value a health payload, and a sender that is not a Life Dashboard app uses an identifier of its own (S11, S16, R36).
- Pairing: the fragment is the standard part, each sender has its own landing page, and `pairing.md` lists the known ones.
- `method` (`rmssd` or `sdnn`) on `heart_rate_variability` (R28, S12, S17).
- `relation_to_meal` and `meal_type` on `blood_glucose`, `body_position` and `measurement_location` on `blood_pressure`. No app sends them yet.
- Plausible ranges in the schema (`minimum`, `maximum`, `exclusiveMinimum`). Receivers log a value outside one and do not reject the payload.
- R25: a tombstone keeps the `timestamp` of the deleting payload, which decides where `sequence` cannot, so a replay after a new install does not bring a deleted record back.
- R29, R30, S10: one way to parse a body. Invalid UTF-8, `NaN` and `Infinity` are refused with `400`, a byte order mark may be skipped, `"protocol": null` reads as absent.
- R26, S8, S13: when plain HTTP is in order. R27, S9, S14: 32 random bytes for a generated secret, a warning for a short typed one. S15: a choice of record types per address.
- R31 to R35 and R37 give a number to rules that were prose: `sequence` handling, buckets, fields kept when a newer copy leaves them out, a deleted iOS sleep stage, the local day of a record.
- [GOVERNANCE.md](GOVERNANCE.md): who edits the specification and how decisions are made, how anyone, other senders included, proposes a field or a record type, how the maintainer of another implementation becomes a co-editor, and what 1.x promises: no breaking change within 1.x, a 2.0 announced at least 6 months before it is released, and security fixes for the latest 1.x. Implementations that pass the MUST cases may say they speak the Life Dashboard Protocol 1.x, with a badge.
- **Vectors**: cases for the rules of 1.2: heartbeats, a deletion payload with a writeback block, buckets, fields a newer copy leaves out, a replay after a reinstall, bodies that are not JSON, `"protocol": null`, another sender's `source` and heart rate variability with `method`. `payloads.json` is version 3, with 51 cases.
- `vectors/check_sender.py` checks one captured request of a sender, and `vectors/senders.json` holds 45 requests with the verdict it gives. `check_receiver.py --state-command` compares what a receiver stores with each case's `state`.
- The reference receivers store buckets, and keep the payload's `source` with every record and day.
- [examples/](examples/): a Node-RED flow and an n8n workflow that check `X-Signature` over the raw body and hand the verified payload on, checked against the vectors in CI.
- The Python reference receiver as a container image, `ghcr.io/owen282000/life-dashboard-protocol-receiver`, published with every release for amd64 and arm64 with a provenance attestation.
- Issue forms to propose a field or a record type and to report a sender or a receiver that disagrees with the specification. Questions go to Discussions.
- README: how the protocol compares with Health Auto Export's JSON export, HC Webhook, Open Wearables, the Home Assistant app and Open mHealth with IEEE 1752.1.

### Changed

- One definition of a heartbeat: a health payload with a `writeback` block and nothing else to act on. A payload with a `writeback` block and deletions is a deletion payload.
- A generated secret is at least 32 bytes, where `pairing.md` asked for 128 bits.
- `security.md` explains why the signature has no timestamp, what a replay can still do after a new install, and how a receiver bounds slow connections.
- Vector format: `since` on a case, `body_base64` next to `body`, `"valid": false` on a body no sender may write, `state.buckets`, and `hrv`. `check_receiver.py --wait` waits until the receiver answers a `GET`.
- ADOPTERS.md: how to be listed, with the `check_receiver.py` recipe for CI. A project is listed only with its maintainer's consent.

### Clarified

- The iPhone app rounds `body_mass_index.kilograms_per_square_meter` to 1 decimal ([platforms.md](spec/platforms.md)).

### Fixed

- `exercise-types.md`: iOS `stair_climbing` is a stair climbing machine (Android `stair_climbing_machine`, 69) and iOS `stairs` real stairs (Android `stair_climbing`, 68). The table had them the other way round.
- The reference receivers keep a tombstone's `timestamp`, so a payload of an old install no longer brings a deleted record back after a reinstall (R25).
- The reference receivers keep `kcal`, `meters` and `slots` that a newer copy leaves out (R34).
- The reference receivers parse a body the same way: strict JSON in UTF-8, a byte order mark skipped, `"protocol": null` read as none (R29, R30). The Python one no longer accepted UTF-16 or dropped the connection on a `sequence` of `1e400`.
- The Python reference receiver no longer stops answering next to 8 stalled connections. Both receivers have a deadline for the headers, the body and every read, and a limit on connections.

## [1.1.0] - 2026-12-05

Describes the iPhone app from 1.16.0; Android 1.36.0 and the receivers are unchanged.

### Added

- **Record types** `body_mass_index` (`kilograms_per_square_meter`) and `waist_circumference` (`meters`), iOS only, instant, from Apple Health's body mass index and waist circumference ([payload.md](spec/payload.md#body), [platforms.md](spec/platforms.md)). A 1.0 receiver ignores them (R4).
- **Schema**: both types.
- **Vectors**: `ios-body-measurements` (SHOULD), an iOS sync with both next to a steps record.

### Clarified

- The specification leads the apps: a field is released here before an app sends it, and both apps check that in CI against the schema of a release ([spec/README.md](spec/README.md#versioning), [CONTRIBUTING.md](CONTRIBUTING.md#how-the-specification-changes)). Until now the text said the specification followed the apps.

## [1.0.1] - 2026-12-04

Tooling only. The specification, the schema and the vectors are unchanged apart from the version they name; a receiver or app that follows 1.0.0 follows 1.0.1.

- **Vectors**: [check_receiver.py](vectors/check_receiver.py) posts the payload vectors to a running receiver and checks the status of every request and that no response looks like a signed answer (R12). It cannot see what a receiver stores. [Check your receiver in CI](vectors/README.md#check-your-receiver-in-ci) has an example workflow for GitHub Actions and the schema check for your own sample payloads. CI runs it against both reference receivers.

## [1.0.0] - 2026-12-04

The first written version. It describes what Life Dashboard for Android 1.36.0 and Life Dashboard for iPhone 1.15.0 send, and what the Home Assistant integration 1.8.1 and the Life Dashboard Stack 1.3.0 do as receivers.

- **Specification**: the signed request and its response statuses ([transport.md](spec/transport.md)), every key, type and unit of the body ([payload.md](spec/payload.md)), repeats, ordering on `sequence`, tombstones, new installs, deletions, sleep sessions, daily totals, buckets and backfill ([behaviour.md](spec/behaviour.md)), the differences between Android and iOS ([platforms.md](spec/platforms.md)), every exercise type ([exercise-types.md](spec/exercise-types.md)), security and privacy ([security.md](spec/security.md)), and the optional pairing link ([pairing.md](spec/pairing.md)) and signed answer ([answers.md](spec/answers.md)).
- **Conformance**: one numbered list of receiver and sender requirements, and a versioning policy, in [spec/README.md](spec/README.md#conformance). A body without a `protocol` field is 1.x; a later major version carries `protocol`.
- **Schema**: JSON Schema draft-07 for every request body of both apps, with open objects.
- **Vectors**: payload vectors built from the apps' documentation and code and checked against the schema, and the answer vectors copied from the Home Assistant integration.
- **Reference receivers** in Python and TypeScript, tested against the vectors.

[Unreleased]: https://github.com/owen282000/life-dashboard-protocol/compare/1.5.0...HEAD
[1.5.0]: https://github.com/owen282000/life-dashboard-protocol/releases/tag/1.5.0
[1.4.0]: https://github.com/owen282000/life-dashboard-protocol/releases/tag/1.4.0
[1.3.0]: https://github.com/owen282000/life-dashboard-protocol/releases/tag/1.3.0
[1.2.0]: https://github.com/owen282000/life-dashboard-protocol/releases/tag/1.2.0
[1.1.0]: https://github.com/owen282000/life-dashboard-protocol/releases/tag/1.1.0
[1.0.1]: https://github.com/owen282000/life-dashboard-protocol/releases/tag/1.0.1
[1.0.0]: https://github.com/owen282000/life-dashboard-protocol/releases/tag/1.0.0
