# Six-foot Crawler

[Illustrated steps in English, Norwegian Bokmål, Russian and German](../../../../../robots/six-foot-crawler/BUILD.md) · [Programs](../../../../../robots/six-foot-crawler/PYTHON.md) · [Parts](parts.md) · [Measurements and ideas](SOURCES.md) · [Credits](CREDITS.md)

![Six-foot Crawler](../../../../../robots/six-foot-crawler/guide/cover.webp)

## Regeneration

The authoritative rigid transforms are in [model.ldr](model.ldr). The [plan](plan.json) references stable instance IDs. It describes the 88 build steps, cable routes and three battery service views. Edit the plan and the model together. The generator writes the family placement index, inspection reader, service data and Brick Studio reader. The flexible cables have keyed ends and their own inventory in the plan.

From the repository root, use the [drawing environment](../../../../../tools/README.md) and the verified [LDraw library](../../../../../ldraw/README.md).

```sh
folder=cad/animals/geometry/models/fll-372
python ldraw/check.py cad
python cad/step_plan.py "$folder"
python "$folder/generate.py" --data
python "$folder/generate.py"
python "$folder/generate.py" --check
python "$folder/../check_animal_fit.py" ldraw/used-parts.zip --ids 372
python tools/routine-check/routine.py "$folder/model.ldr" "$folder/reader.json" --library ldraw/used-parts.zip --sets 45544
python tools/routine-check/count_guide.py robots/six-foot-crawler/guide/model.json --sets 45544
```
