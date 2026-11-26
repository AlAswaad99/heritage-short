import json
from pathlib import Path

import typer

from . import cache, config, storyboard, timeline
from . import smoke as smoke_mod
from .stages import assemble, keyframes, music, narration, script, shots

app = typer.Typer(no_args_is_help=True, add_completion=False, help="Heritage Short pipeline")
ShotOpt = typer.Option(None, "--shot", "-s", help="Only this shot id, e.g. s03")


def _load() -> dict:
    try:
        return storyboard.load()
    except storyboard.StoryboardError as e:
        typer.secho(str(e), fg="red")
        raise typer.Exit(1) from None


@app.command()
def validate():
    """Validate storyboard.json against the schema."""
    sb = _load()
    typer.secho(f"storyboard.json is valid: {len(sb['shots'])} shots", fg="green")


@app.command()
def smoke():
    """Call every provider once and log latency to runs.jsonl."""
    for name, status in smoke_mod.run():
        typer.echo(f"{name:<30} {status}")


@app.command("narration")
def narration_cmd(shot: str | None = ShotOpt,
                  audition: str | None = typer.Option(None, help="Comma-separated voices to audition")):
    """Generate narration audio (one file per shot)."""
    sb = _load()
    if audition:
        for p in narration.audition(sb, shot or sb["shots"][0]["id"], audition.split(",")):
            typer.echo(p.relative_to(config.ROOT))
        return
    for sid, p in narration.run(sb, shot).items():
        typer.echo(f"{sid}  {p.relative_to(config.ROOT)}")


@app.command("translate")
def translate_cmd():
    """Draft English subtitles from the Amharic narration for review."""
    sb = _load()
    for sid, en in script.translate(sb).items():
        current = storyboard.shot(sb, sid)["narration"]["en"]
        typer.echo(f"{sid}  draft:   {en}\n     current: {current}")


@app.command("keyframes")
def keyframes_cmd(shot: str | None = ShotOpt):
    """Generate character sheets, then one keyframe per shot."""
    sb = _load()
    for sid, p in keyframes.run(sb, shot).items():
        typer.echo(f"{sid}  {p.relative_to(config.ROOT)}")


@app.command("shots-export")
def shots_export(shot: list[str] | None = typer.Option(None, "--shot", "-s", help="Shot ids, repeatable")):
    """Bundle pending Wan 2.2 jobs for Kaggle or Colab."""
    out = shots.export(_load(), shot)
    typer.echo(f"bundle ready: {out}" if out else "no pending Wan jobs (all cached or Ken Burns)")


@app.command("shots-import")
def shots_import(results_dir: Path):
    """Import Wan 2.2 clips and results.json downloaded from Kaggle."""
    typer.echo(f"imported: {', '.join(shots.import_results(results_dir)) or 'nothing'}")


def _total(sb: dict) -> float:
    return timeline.build(sb, narration.durations(sb))["total"]


@app.command("music")
def music_cmd():
    """Generate ACE-Step score candidates locally (needs ACESTEP_DIR)."""
    sb = _load()
    for seed, p in music.run(sb, _total(sb)).items():
        typer.echo(f"seed {seed}  {p.relative_to(config.ROOT)}")


@app.command("music-export")
def music_export():
    """Bundle the ACE-Step job for a Kaggle GPU."""
    sb = _load()
    out = music.export(sb, _total(sb))
    typer.echo(f"bundle ready: {out}" if out else "all music candidates are cached")


@app.command("music-import")
def music_import(results_dir: Path):
    """Import score candidates and results.json downloaded from Kaggle."""
    sb = _load()
    seeds = music.import_results(sb, _total(sb), results_dir)
    typer.echo(f"imported seeds: {', '.join(map(str, seeds)) or 'nothing'}")


@app.command("music-audition")
def music_audition():
    """Mix each score candidate under the narration for listening."""
    paths = assemble.music_auditions(_load())
    typer.echo("\n".join(str(p) for p in paths) or "no candidates yet; run music-export / music-import first")


@app.command()
def radio():
    """Narration over placeholder music on black: the first user test."""
    sb = _load()
    narration.run(sb)
    typer.echo(assemble.radio(sb))


@app.command("assemble")
def assemble_cmd():
    """Edit both aspect ratios from whatever is cached."""
    for orient, p in assemble.film(_load()).items():
        typer.echo(f"{orient}  {p}")


@app.command()
def film():
    """Run the whole pipeline end to end."""
    sb = _load()
    narration.run(sb)
    keyframes.run(sb)
    pending = shots.pending(sb)
    if pending:
        ids = ", ".join(j["shot"] for j in pending)
        typer.secho(f"no Wan clip for {ids}; using Ken Burns on the keyframe "
                    "(see FAILURES.md; `heritage shots-export` makes the clips on a GPU)", fg="yellow")
    if sb["music"]["chosen_seed"] is None:
        typer.secho("music.chosen_seed is null; using placeholder music", fg="yellow")
    for orient, p in assemble.film(sb).items():
        typer.echo(f"{orient}  {p}")


@app.command("last-run")
def last_run():
    """Summarise the most recent run in runs.jsonl: new model calls vs cache hits."""
    rows = [json.loads(line) for line in config.RUNS.read_text(encoding="utf-8").splitlines() if line.strip()]
    rows = [r for r in rows if r.get("run_id") not in (None, "manual")]
    if not rows:
        typer.echo("runs.jsonl is empty")
        return
    run_id = rows[-1]["run_id"]
    run = [r for r in rows if r["run_id"] == run_id]
    calls = [r for r in run if not r.get("cache_hit")]
    typer.echo(f"run {run_id}  started {run[0]['ts']}  "
               f"{len(calls)} model call(s), {len(run) - len(calls)} cache hit(s)")
    for r in calls:
        typer.secho(f"  NEW  {r['stage']:<10} {str(r.get('shot')):<8} {r['model']:<40} {r.get('status')} "
                    f"{r.get('latency_s')} s", fg="green" if r.get("status") == "ok" else "red")
    hits = {}
    for r in run:
        if r.get("cache_hit"):
            hits[r["stage"]] = hits.get(r["stage"], 0) + 1
    for stage, n in hits.items():
        typer.echo(f"  hit  {stage:<10} {n} artifact(s) reused")


@app.command()
def status():
    """Show which artifacts are current, stale or missing for each shot."""
    sb = _load()
    durs = narration.durations(sb)
    manifest = cache.Manifest()

    def state(stage: str, sid: str, current: bool) -> str:
        return "ok" if current else ("stale" if manifest.get(stage, sid) else "-")

    for s in sb["shots"]:
        kf = state("keyframes", s["id"], keyframes.current(sb, s) is not None)
        nar = f"{durs[s['id']]:.1f}s" if s["id"] in durs else state("narration", s["id"], False)
        clip = "wan" if shots.current(sb, s) else "kenburns"
        typer.echo(f"{s['id']}  narration {nar:<7} keyframe {kf:<6} motion {clip}")
    tl = timeline.build(sb, durs)
    typer.echo(f"total {tl['total']:.1f}s")
    typer.echo(json.dumps({"chosen_seed": sb["music"]["chosen_seed"]}))


if __name__ == "__main__":
    app()
