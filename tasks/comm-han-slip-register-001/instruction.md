# Reconnect a fragmented photographic record of Han slips

A conservation archive contains three sets of details of the same bound slips. For each upright upper fragment, recover its continuation through a middle fragment and a lower fragment. Use the photographed material only. This is a reconstruction of photographic strips, not a proposed ancient reading order.

The three contact sheets in /workspace are upper.png, middle.png and lower.png. In each sheet the 32 details are numbered 1 to 32, left to right in rows of eight, starting at the top. Each detail is used once. Upper and lower fragments do not overlap. The middle fragments are from a different camera view and cover the gap. Middle and lower fragments can each be upside down.

Return a JSON object with keys U01 through U32 in upper-sheet order. Each value is [middle ID, middle rotation, lower ID, lower rotation]. Use integer IDs and the rotation in degrees required to restore upright orientation (0 or 180). All links and rotations must be correct.

Photographic details adapted from Tbatb, CC BY-SA 4.0. See NOTICE.

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.
