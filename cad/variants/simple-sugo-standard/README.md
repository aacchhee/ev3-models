# Simple SuGO Standard source

Follow the [step plan standard](../../../STEP-PLANS.md), [drawing rules](../../../BUILDING-GUIDE-RULES.md) and [regeneration recipe](../README.md#selected-steps). Use the [reader guide](../../../robots/simple-sugo-standard/README.md) to check the result.

Edit [the plan](plan.json), [base and flag placements](model.ldr) and [second sensor placements](second-sensor.ldr). Preserve the ID immediately above each physical part. The first 111 IDs belong to the base, 112–132 to the flag and 133–138 to the second colour sensor. The sensor is introduced before the flag in the guide. IDs do not determine insertion order.

The plan holds the captions, trays by part reference, camera choices, cable routes and details. The Python files interpret the plan and draw it. The original `base.ldr`, `ball.py` and `design.py` record how the source geometry was derived. Do not maintain a second build sequence there.

To inspect the flag axle, run these commands from the repository root.

```sh
python cad/step_plan.py cad/variants/simple-sugo-standard --step flag-axle --output build/check/flag-axle.ldr
python cad/variants/generate.py simple-sugo-standard --only flag-axle --output build/check
```

The first file shows the installed axle, arm and pin on the base. The separate flag and optional second sensor are absent from this view. The numbered WebP shows insertion. The single side cutaway shows the axle seated in the red hub with three studs outside the long beam. Check the support pin four studs from that beam.

Retain the [source credits](../README.md#credits) with any adapted pictures or assembly exports.
