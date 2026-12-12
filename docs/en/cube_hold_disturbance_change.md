# Reviewed vertex hold and disturbance requirement change

`cube.change-request.hold-disturbance@hold-disturbance-reviewed-20261212-1` requires disturbance tests for `R-HOLD`. The source is the November 15 reviewed revision, `requirements-review-20261115-3`. Human acceptance of the change is recorded in `cube.review.hold-disturbance@hold-disturbance-reviewed-20261212-1`.

## Reviewed requirement

The Cube shall balance on the target corner without external support for at least 3 s from the trigger specified for each trial. Test unforced release, `confirm-a`, and `confirm-b` in separate trials. In each disturbance trial, maintain the target support vertex from release through the trial end. The estimated closed-loop time constant is about 1 s. Three seconds allow about three time constants to observe settling.

- In unforced trials, assess the first 3 s from manual release.
- Both disturbance simulations are scheduled from 0.00 to 6.00 s. Apply the pulse at exactly 3.00 s and assess the interval from 3.00 to 6.00 s. These times align with the 15 ms control period. Check loaded contact at the target vertex on every control sample after release, including the interval before the pulse. Missing contact evidence prevents a pass.
- `confirm-a` applies a 0.18 s body-torque pulse with world components `[+0.025, −0.035, 0]` N·m.
- `confirm-b` applies a 0.21 s body-torque pulse with world components `[−0.035, +0.025, 0]` N·m.

Apply `R-TILT`, `R-RMS`, and `R-DRIFT` to the applicable interval. The same interval defines the scope of monitoring for `R-YAW` and repetition for `R-REPEAT`. Their existing numerical limits apply. Define the torque fixture, axis alignment, onset and torque tolerances, and measurement uncertainty before hardware verification.

## Run the reviewed cases

The canonical store records the change and the human decision. Materialize the executable snapshot separately. Use a source store with [restored evidence](../../projects/balancing-cube/README.md#restore-and-inspect) to run Engineering Agents.

```sh
PYTHONPATH=src python projects/balancing-cube/propose_hold_disturbance.py \
  --source-store /path/to/restored-store --preview-store /path/to/new-preview-store
```

Select snapshot revision `hold-disturbance-reviewed-20261212-1` in the preview store. Keep its results traced to that revision and its trial plans. Hardware conformance requires hardware verification.
