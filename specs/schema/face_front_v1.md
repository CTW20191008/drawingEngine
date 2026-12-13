# face_front/v1

Normalized face sticker parameters. Origin = head center, unit = distance to `head_right`.
+x right, +y down (matches Cell). Prefer **long faces**: `head.ry` often `> 1.0`.

## Landmarks (annotator order)

1. head_center 2. head_right (cheek, not ear) 3. **head_bottom** (chin → long oval)
4. muzzle_center 5. muzzle_right
6. eye_left 7. eye_right
8. **horn_left_base** 9. horn_left_tip 10. **horn_right_base** 11. horn_right_tip
12. **ear_left** 13. **ear_right**
14. patch_center 15. patch_edge (optional size)

## Spec fields

- `head`: `{cx,cy,rx,ry,fill?}` — ry from chin
- `muzzle`, `eyes`, `horns` (tip+base), `ears` (from clicks)
- `patch` optional / cow default
- `nostrils`
