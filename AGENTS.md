# MotionGuru direction

When a creator asks for a move by description, search moves/catalog.json using English or Roman Telugu. Each row holds ID, technical name, English description, Tinglish description, direction and search hints. Treat names as vocabulary and preserve stable IDs.

## Identify a move
Use short distinctive terms with `node direct.mjs find chuttu`. For longer conversational requests, infer the intent from the catalog. Give a name and a visible cue that separates nearby choices. If a face gets bigger, look for changing foreground perspective before deciding between C03 and C04. If the reference is inconclusive, describe both possibilities. Offer the gallery in index.html for comparison.

## Direct a shot
Use the selected IDs and their order, apply the user's actual duration, subject, aspect ratio and constraints, then write an editable VIDEO.md when a shot list is requested. The CLI defaults to two seconds per shot. Change those defaults in the output for measured speech or other timing. If moves overlap, bind each to its own layer and specify simultaneous intervals. Preserve unselected material and prior edits. A flat crop can simulate magnification but cannot recover hidden geometry. Label simulations. Distinguish a written brief from a rendered edit.

## Teach a new term
Ask what changes on screen and what must stay fixed. Supply a common technical name, one original example in the requested language and a measurable direction. When asked to implement a new entry, follow README.md. Test at start, middle and end. Never include personal uploads or third-party samples without permission.
