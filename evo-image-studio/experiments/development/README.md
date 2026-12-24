# Development evidence

`initialization/` holds 12 completed runs comparing generic spatial initialization
(coordinate, quadratic and sine seed expressions) off and on, on checker, rings and
disk, development seeds 101 and 103, population 96, 100 offspring generations. Each
run includes its program, exact arrays and history. The full budget is 9,696
candidate scores per run. Reproduce with
`python -m experiments.init_trial --out experiments/new-init-trial`.

The trial improved disk and ring MSE on its two seeds, with little checker benefit.
It is an exploratory comparison, not a blinded test. Wall times from different
sessions have different background load and should not be used to attribute small
speed changes to initialization.
