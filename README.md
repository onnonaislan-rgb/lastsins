# LAST SINS Character Lab (Stage 1)
ALL ART IS PLACEHOLDER. No finished assets yet. No textures, no paid services, no third-party assets.

specs/*.json -> tools/generate.py -> characters/*.glb -> Godot 4.4 -> APK
To make a character: copy a spec, edit it, commit.

Parts: head, face, hair, body, outfit, accessory (separate meshes, one skeleton).
face: width/length/jaw/chin, eye gap/w/h/tilt/lid. hair.locks: root, dir, w, curl.

Limits: rigid per-bone skinning (joints show seams), no hair collision, simple nose-less face,
plain glTF (not VRM yet). Parts are chosen at generation time, not swapped at runtime.

Next: finished-quality head and body topology, textures, collision, text/reference -> spec.
