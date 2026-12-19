"""Record a change request or materialize its executable preview in a separate store."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
from shutil import copytree

from wabi_ledger.model import make_record, ref
from wabi_ledger.store import Store

from refine_model import load_records

ROOT = Path(__file__).resolve().parent
PROJECT = "balancing-cube"
REVISION = "hold-disturbance-reviewed-20261212-1"
PREVIOUS_DRAFT = "hold-disturbance-draft-20261129-2"
DECISION = "cube.review.hold-disturbance"
SOURCE = "requirement-scoring-20261115-2"
REVIEWED = "requirements-review-20261115-3"
SNAPSHOT = "cube.simulation.snapshot"
CHANGE = "cube.change-request.hold-disturbance"
HOLD = "O-HOLD-INTERVAL"
AFFECTED = {"R-HOLD", "R-DRIFT", "R-RMS", "R-TILT", "R-YAW", "R-REPEAT"}
CONDITION = ("Verify all specified conditions. Start the 3 s interval at manual release in the "
             "unforced trials and at external torque onset in each confirm-a and confirm-b trial. "
             "Maintain the target support vertex continuously from release through the end of each trial.")
CONDITION_JA = ("指定した全条件で検証する。外乱なし試験は手動解放、confirm-aとconfirm-b試験は"
                "外乱トルクの開始から3 sを保持区間とする。解放から各試験の終了まで対象頂点での"
                "支持を連続して維持する。")
RATIONALE = ("The estimated closed-loop time constant is about 1 s. Allow about three time constants "
             "after release or disturbance onset to observe settling.")
RATIONALE_JA = "想定する閉ループ時定数は約1 sであり、解放または外乱入力後の整定を約3時定数に当たる3 sで確認する。"


def record(id, kind, data, *, owner="cube.system", links=(), actor=None):
    return make_record(project_id=PROJECT, id=id, revision=REVISION, kind=kind, product_node=owner,
                       created_at="2026-12-12T03:00:00+00:00", actor=actor or {"type": "agent", "id": "codex"},
                       data=data, links=list(links))


def build_request(source):
    profiles = {}
    for condition in source["data"]["plan"]["validation"]["conditions"]:
        if condition["id"] in {"confirm-a", "confirm-b"}:
            pulse, = condition["disturbances"]
            profiles[condition["id"]] = {**copy.deepcopy(pulse), "start_s": 3.0}
    if profiles.keys() != {"confirm-a", "confirm-b"}:
        raise ValueError("The source snapshot is missing a required confirmation profile")
    return record(CHANGE, "requirement_change_request", {
        "name": "Three-second balancing hold and required disturbance rejection",
        "status": "reviewed", "approval_state": "human_reviewed", "supersedes": ref(CHANGE, PREVIOUS_DRAFT),
        "request_source": "Stakeholder change instruction on 2026-11-29 (Asia/Tokyo)",
        "review_decision_ref": ref(DECISION, REVISION),
        "source_snapshot_ref": ref(source),
        "reviewed_requirements_snapshot_ref": ref(SNAPSHOT, REVIEWED),
        "affected_requirement_refs": [ref(id, REVIEWED) for id in sorted(AFFECTED)],
        "operating_parameter_ref": ref(HOLD, REVIEWED),
        "previous_interval_s": 10, "proposed_interval_s": 3,
        "proposed_statement": "The Cube shall balance on the target corner without external support for at least 3 s from the trigger specified for each trial.",
        "conditions": [CONDITION], "rationale": RATIONALE,
        "disturbance_profiles": profiles,
        "disturbance_definition": "One rectangular external body-torque pulse per disturbed trial. Apply both profiles at 3.00 s after release in a simulation scheduled to end at 6.00 s. Components are in the simulation world frame in N m.",
        "preview_snapshot_ref": ref(SNAPSHOT, REVISION),
        "verification": "Test unforced manual release and each of the two disturbance profiles. Use the applicable interval for the existing tilt and drift criteria. Verify on hardware with calibrated torque and measured onset.",
        "open_items": ["Define the hardware torque fixture, axis alignment, onset and amplitude tolerances, and measurement uncertainty before physical verification."],
        "translations": {"ja": {
            "name": "3秒の頂点保持と外乱への耐性",
            "statement": "Cubeは、各試験で定める開始事象から3 s以上、外部支持なしで対象頂点の倒立を維持しなければならない。",
            "conditions": [CONDITION_JA], "rationale": RATIONALE_JA,
        }},
    })


def build_decision():
    reviewer = {"type": "human", "id": "hirototamura"}
    return record(DECISION, "review_decision", {
        "decision": "accepted", "reviewed_on": "2026-12-12", "reviewed_timezone": "Asia/Tokyo",
        "reviewer": reviewer, "source_proposal_ref": ref(CHANGE, PREVIOUS_DRAFT),
        "scope": ["three-second hold interval", "mandatory confirm-a and confirm-b disturbance trials",
                  "3.00 s scheduled onset and 6.00 s scheduled simulation end"],
        "authorization": "The stakeholder declared the requirements revision reviewed and authorized merging the three PRs.",
        "physical_verified": False,
    }, actor=reviewer)


def build_preview(history):
    by_ref = {(r["id"], r["revision"]): r for r in history}

    def resolve(reference):
        return by_ref[reference["id"], reference["revision"]]

    change = by_ref[CHANGE, REVISION]
    proposal = change["data"]
    decision = resolve(proposal["review_decision_ref"])
    if decision != build_decision():
        raise ValueError("The reviewed requirements must resolve to the recorded human decision")
    source = resolve(proposal["source_snapshot_ref"])
    duration = proposal["proposed_interval_s"]
    context = source["data"]["context_refs"]
    affected = set(AFFECTED) | {HOLD} | {"cube.verify." + id for id in AFFECTED}
    affected.update(p["id"] for p in context["kdps"]
                    if any(r["id"] in AFFECTED for r in resolve(p)["data"]["requirement_refs"]))

    def retarget(value):
        if isinstance(value, list):
            return [retarget(x) for x in value]
        if not isinstance(value, dict):
            return value
        if set(value) == {"id", "revision"} and value["id"] in affected and value["revision"] == REVIEWED:
            return ref(value["id"], REVISION)
        historical = {"source_record", "source_snapshot_ref", "review_decision_ref", "supersedes"}
        return {k: copy.deepcopy(v) if k in historical else retarget(v) for k, v in value.items()}

    preview = []
    for id in sorted(affected):
        old = by_ref[id, REVIEWED]
        data = retarget(old["data"])
        data.update(supersedes=ref(old), change_request_ref=ref(change))
        if old["kind"] in {"requirement", "verification_case"}:
            ja = data["translations"]["ja"]
            data["conditions"] = [CONDITION if "10 s" in s else s for s in data["conditions"]]
            ja["conditions"] = [CONDITION_JA if "10 s" in s else s for s in ja["conditions"]]
            data.update(status="reviewed" if old["kind"] == "requirement" else "planned",
                        approval_state="human_reviewed", physical_verified=None, review_decision_ref=ref(decision))
        if id in {"R-HOLD", "cube.verify.R-HOLD"}:
            data["acceptance_criteria"].update(value=duration,
                                               required_conditions=["unforced", "confirm-a", "confirm-b"])
            ja.update(acceptance_criteria=CONDITION_JA)
            item = {"id": "R-HOLD.TBR.2", "description": proposal["open_items"][0], "owner": "cube.verification"}
            data["unresolved_items"].append(item)
            ja["unresolved_items"].append({**item, "description": "実機試験前に外乱治具、軸合わせ、開始時刻・トルクの許容差、計測不確かさを定義する。"})
        if id == "R-HOLD":
            data.update(name="Vertex hold after release or disturbance onset", value=duration,
                        statement=proposal["proposed_statement"], rationale=RATIONALE,
                        status_semantics="Human-reviewed requirement; hardware verification is tracked independently.")
            ja.update(name="解放または外乱入力後の頂点保持", statement=proposal["translations"]["ja"]["statement"],
                      rationale=RATIONALE_JA)
        if id == HOLD:
            data.update(value=duration, rationale=RATIONALE, origin="human_design_decision",
                        purpose="Hold duration measured from manual release or external torque onset.")
        preview.append(record(id, old["kind"], data, owner=old["product_node"], links=retarget(old["links"])))

    snapshot = retarget(source["data"])
    contract_ref = ref(source["data"]["scoring_contract_ref"]["id"], REVISION)
    scoring = snapshot["contract"]["requirement_scoring"]
    scoring.update(ref=contract_ref, supersedes=source["data"]["scoring_contract_ref"],
                   approval_state="human_reviewed", change_request_ref=ref(change), review_decision_ref=ref(decision))
    scoring.pop("authorization", None)
    for rule in scoring["rules"]:
        if rule["requirement_ref"]["id"] == "R-HOLD":
            rule["limit"] = duration
    screening = snapshot["contract"]["screening"]
    screening.update(required_duration_s=duration,
                     hold_window={"profiles": proposal["disturbance_profiles"], "change_request_ref": ref(change),
                                  "require_exact_control_tick": True, "require_continuous_target_support": True})
    for rule in screening["criteria"]:
        if rule["requirement_ref"]["id"] == "R-HOLD":
            rule["limit"] = duration

    plan = snapshot["plan"]
    unforced = [{**condition, "disturbances": []} for condition in plan["exploration"]["conditions"]]
    profiles = proposal["disturbance_profiles"]
    disturbed = [{**condition, "disturbances": [profiles[condition["id"]]]}
                 for condition in plan["validation"]["conditions"] if condition["id"] in profiles]
    for stage in ("exploration", "validation"):
        plan[stage]["conditions"] = copy.deepcopy(unforced + disturbed)
    plan["revision"] = snapshot["contract"]["revision"] = REVISION
    plan["objective"]["contract_ref"] = contract_ref
    # The scoring source changed. The model, saved controller and campaign evidence remain pinned.
    snapshot["context_refs"]["scoring_contract"] = contract_ref
    revised_data = {r["id"]: r["data"] for r in preview}
    snapshot["kdps"]["entries"] = [revised_data.get(p["id"], p) for p in snapshot["kdps"]["entries"]]
    snapshot["mission"]["requirements"] = [revised_data.get(p["id"], p) for p in snapshot["mission"]["requirements"]]
    snapshot["operating_parameters"]["hold_interval_s"] = duration
    snapshot.update(supersedes=ref(source), source_snapshot_ref=ref(source), scoring_contract_ref=contract_ref,
                    requirements_approval_state="human_reviewed", change_request_ref=ref(change),
                    review_decision_ref=ref(decision),
                    trial_scope="Reviewed release and disturbance hold windows. Numerical development on corner 000; no hardware verification.")
    snapshot["numerical_test_case_refs"] = {}
    for stage in ("exploration", "validation"):
        case = record("cube.test-case.hold-disturbance." + stage, "test_case", {
            "stage": stage, "snapshot_ref": ref(SNAPSHOT, REVISION), "change_request_ref": ref(change),
            "approval_state": "human_reviewed", "execution_status": "not_run",
            "evaluation_contract_ref": contract_ref, "test_matrix": copy.deepcopy(plan[stage]),
            "evidence_scope": "numerical_development",
        }, owner="cube.verification")
        preview.append(case)
        snapshot["numerical_test_case_refs"][stage] = ref(case)
    preview.append(record(contract_ref["id"], "evaluation_contract", copy.deepcopy(scoring), owner="cube.verification"))
    preview.append(record(SNAPSHOT, "simulation_snapshot", snapshot, owner=source["product_node"],
                          links=[{"type": "derive", "target": ref(source)}]))
    return preview


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-store", type=Path, default=ROOT / "store")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--record-request", action="store_true")
    mode.add_argument("--preview-store", type=Path, help="New directory for an isolated preview copy")
    args = parser.parse_args()
    source = args.source_store.resolve()
    history = load_records(source)
    if args.record_request:
        baseline = next(r for r in history if (r["id"], r["revision"]) == (SNAPSHOT, SOURCE))
        print(json.dumps(Store(source).import_records([build_request(baseline), build_decision()]), indent=2))
        return
    target = args.preview_store.resolve()
    if target == source or source in target.parents:
        parser.error("The preview store must be outside the source store")
    rows = build_preview(history)
    target.mkdir(parents=True, exist_ok=False)
    copytree(source / "commits", target / "commits")
    print(json.dumps(Store(target).import_records(rows), indent=2))


if __name__ == "__main__":
    main()
