from __future__ import annotations

import argparse
import json
from pathlib import Path

from .common import read_json,write_json
from .compiler import compile_prompt
from .catalog import import_asset_candidates, import_map_points
from .patcher import apply_natural_patch,apply_operations
from .planner import build_plan
from .resolver import load_catalogs,resolve_spec
from .validator import validate_spec
from .translator import build_scenario_framework_manifest


def project_root()->Path: return Path(__file__).resolve().parents[3]

def build_parser()->argparse.ArgumentParser:
    p=argparse.ArgumentParser(prog="TMWF_ScenarioAuthor",description="Prompt-driven scenario authoring for TMWF.")
    sub=p.add_subparsers(dest="command",required=True)
    c=sub.add_parser("create",help="Compile an English prompt into ScenarioSpec JSON."); src=c.add_mutually_exclusive_group(required=True); src.add_argument("--prompt"); src.add_argument("--prompt-file"); c.add_argument("--template"); c.add_argument("--out",required=True)
    v=sub.add_parser("validate",help="Validate a ScenarioSpec JSON file."); v.add_argument("spec")
    b=sub.add_parser("plan",help="Resolve a ScenarioSpec and emit a Workbench/runtime build plan."); b.add_argument("spec"); b.add_argument("--asset-catalog",action="append",default=[]); b.add_argument("--map-catalog",action="append",default=[]); b.add_argument("--out-plan",required=True); b.add_argument("--out-report",required=True); b.add_argument("--strict",action="store_true")
    pa=sub.add_parser("patch",help="Regenerate a ScenarioSpec from a natural-language or structured patch."); pa.add_argument("spec"); g=pa.add_mutually_exclusive_group(required=True); g.add_argument("--instruction"); g.add_argument("--instruction-file"); g.add_argument("--operations"); pa.add_argument("--out",required=True)
    bu=sub.add_parser("build",help="Compile, validate, resolve and plan in one command."); src2=bu.add_mutually_exclusive_group(required=True); src2.add_argument("--prompt"); src2.add_argument("--prompt-file"); bu.add_argument("--template"); bu.add_argument("--asset-catalog",action="append",default=[]); bu.add_argument("--map-catalog",action="append",default=[]); bu.add_argument("--out-dir",required=True); bu.add_argument("--strict",action="store_true")
    ia=sub.add_parser("import-assets",help="Merge Workbench-exported asset candidates into a verified asset catalog."); ia.add_argument("tsv"); ia.add_argument("--catalog",required=True); ia.add_argument("--catalog-id",default="verified_assets"); ia.add_argument("--provider",default="verified")
    im=sub.add_parser("import-map-points",help="Merge Workbench-captured points into a map catalog."); im.add_argument("tsv"); im.add_argument("--map-id",required=True); im.add_argument("--display-name"); im.add_argument("--catalog",required=True)
    return p

def main(argv:list[str]|None=None)->int:
    args=build_parser().parse_args(argv); root=project_root(); templates=root/"Authoring"/"templates"
    if args.command=="create":
        prompt=args.prompt if args.prompt is not None else Path(args.prompt_file).read_text(encoding="utf-8")
        spec=compile_prompt(prompt,templates,args.template); write_json(args.out,spec); print(args.out); return 0
    if args.command=="validate":
        result=validate_spec(read_json(args.spec)); _print_validation(result); return 0 if result.ok else 2
    if args.command=="plan":
        spec=read_json(args.spec); result=validate_spec(spec); _print_validation(result)
        if not result.ok: return 2
        resolution=resolve_spec(spec,load_catalogs(args.asset_catalog),load_catalogs(args.map_catalog)); plan=build_plan(spec,resolution)
        Path(args.out_plan).parent.mkdir(parents=True,exist_ok=True); Path(args.out_plan).write_text(plan.to_text(),encoding="utf-8")
        write_json(args.out_report,{"ok":not(args.strict and plan.warnings),"warnings":plan.warnings,"stats":plan.stats})
        for warning in plan.warnings: print("WARNING:",warning)
        return 3 if args.strict and plan.warnings else 0
    if args.command=="patch":
        spec=read_json(args.spec)
        if args.operations:
            operations=read_json(args.operations); operations=operations.get("operations",[]) if isinstance(operations,dict) else operations; result_spec=apply_operations(spec,operations)
        else:
            instruction=args.instruction if args.instruction is not None else Path(args.instruction_file).read_text(encoding="utf-8"); result_spec=apply_natural_patch(spec,instruction)
        result=validate_spec(result_spec); _print_validation(result)
        if not result.ok: return 2
        write_json(args.out,result_spec); print(args.out); return 0
    if args.command=="build":
        prompt=args.prompt if args.prompt is not None else Path(args.prompt_file).read_text(encoding="utf-8"); out=Path(args.out_dir); out.mkdir(parents=True,exist_ok=True)
        spec=compile_prompt(prompt,templates,args.template); validation=validate_spec(spec); _print_validation(validation)
        if not validation.ok: return 2
        spec_path=out/f"{spec['scenario']['id']}.scenario.json"; write_json(spec_path,spec)
        resolution=resolve_spec(spec,load_catalogs(args.asset_catalog),load_catalogs(args.map_catalog)); plan=build_plan(spec,resolution)
        plan_path=out/f"{spec['scenario']['id']}.tmwfplan"; plan_path.write_text(plan.to_text(),encoding="utf-8")
        sf_path=out/f"{spec['scenario']['id']}.scenario_framework.json"; write_json(sf_path,build_scenario_framework_manifest(spec))
        report={"ok":not(args.strict and plan.warnings),"warnings":plan.warnings,"stats":plan.stats,"spec":str(spec_path),"plan":str(plan_path),"scenarioFrameworkManifest":str(sf_path)}; write_json(out/f"{spec['scenario']['id']}.build.json",report); print(json.dumps(report,indent=2))
        return 3 if args.strict and plan.warnings else 0
    if args.command=="import-assets":
        print(json.dumps(import_asset_candidates(args.tsv,args.catalog,catalog_id=args.catalog_id,provider=args.provider),indent=2)); return 0
    if args.command=="import-map-points":
        print(json.dumps(import_map_points(args.tsv,args.catalog,args.map_id,display_name=args.display_name),indent=2)); return 0
    return 1

def _print_validation(result)->None:
    for warning in result.warnings: print("WARNING:",warning)
    for error in result.errors: print("ERROR:",error)
    print("ScenarioSpec validation:","PASSED" if result.ok else "FAILED")

if __name__=="__main__": raise SystemExit(main())
