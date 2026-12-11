# Canonical board JSON

Every PCB route converges on this one structure so the same checks and renders run whatever the source format was. Producers: `kicad_extract.py` (KiCad, and anything `convert_native.py` turned into KiCad), `gerber_inventory.py --canonical`, `ipc356_extract.py --apply-to` (adds nets to Gerber data), `ipc2581_extract.py`. Consumers: `pcb_checks.py`, `render_review.py`, `bom_check.py --board`.

Units are millimetres. Angles in degrees.

```text
source:      path, format (kicad_pcb | gerber | IPC-2581), sha256, unmodified (bool),
             coordinate_frame (text), y_up (true for Gerber/IPC-2581 frames; absent/false for KiCad, +Y down)
extraction:  backend, tool_version, lost_information [text]   <- ALWAYS carry this into the report
board:       copper_layer_count, thickness_mm, outline_bbox_mm [x0,y0,x1,y1],
             outline_polygons [[[x,y],...]], stackup [...], design_rules {min_clearance_mm,
             min_track_mm, copper_edge_clearance_mm, min_hole_mm}   (rules only where the source has them)
components:  [{ref, value, footprint, library, side, x, y, rotation_deg, fields{},
               pads:[{number, net, x, y, w, h, angle_deg, drill_mm, type PTH|SMD|CONN|NPTH, layers[]}]}]
tracks:      [{net, layer, width_mm, x1, y1, x2, y2, length_mm, kind?, net_source?}]
vias:        [{net, x, y, diameter_mm, drill_mm, layers[]}]
zones:       [{net, layers[], is_keepout, outline_bbox_mm, filled_area_mm2, filled_polygons{layer:[[[x,y],...]]}, is_filled, net_source?}]
nets:        [names]
connectivity: {unrouted_connections: int | null}
```

Layer names follow KiCad (`F.Cu`, `B.Cu`, `In1.Cu`...). Gerber/IPC-2581 producers map top/bottom copper to `F.Cu`/`B.Cu`.

## Traceability rules

- Every finding location is a coordinate in this frame plus net/layer/ref, so it can be found in the CAD tool. When the frame is Gerber (+Y up) and the user works in KiCad, Y has the opposite sign.
- `lost_information` lists what the source could not provide (e.g. Gerber has no component values; KiCad 7 stack-up not readable from Python). Copy it into the report's "Information not available" section.
- Fields such as `net_source` mark values that were inferred (e.g. a track net propagated from an IPC-D-356 pad). Treat them as "Probable", not "Verified".
