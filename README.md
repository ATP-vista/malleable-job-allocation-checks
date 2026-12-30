Malleable job allocation checks
================================

Verification scripts and reference outputs for core allocation, stationary
response times and integer packing. The article uses these files as S1.

Open a terminal in the directory containing run.py and run

    python3 run.py

Use Python 3.10 or later, with the standard library. No installation,
network, model service, random input or external data are needed. The runner
starts one script at a time in isolated mode with assertions enabled, compares
its printed lines with expected/*.txt and exits with a nonzero status on a
failed assertion or mismatch. To see a complete calculation, run for example

    python3 -I -B recompute.py

What is checked

* examples.py checks the mean demands and prices in Sections 1 and 2.4, the
  two-job choice in Section 6, and the reversed choice at a lower speed.
* finite_check.py maximizes total speed by dynamic programming for hidden
  exponential work. It checks stationary count calculations, including a
  second calculation by excursions at 30 cores. The additional capacities
  and the menu with width three missing are finite diagnostics.
* recompute.py checks the integer and real benchmarks, sums the geometric
  tail of the count distribution, checks the price example and the packing
  margins, and enumerates odd capacities through 101. Dropping the tail
  gives a spurious value below the benchmark at 24 arrivals per second.
  The final diagnostic illustrates why one long job's own work must be
  accounted for separately in Appendix A.3.

Arithmetic uses rational numbers before decimal display. For Table 1 the
rounded triples (response, benchmark, excess) in seconds are

   20/s    0.793    0.750    0.043
   24/s    0.900    0.875    0.025

Both rows use the same rule. They measure error against the corresponding
integer relaxation. The asymptotic bounds and the convergence theorem rely
on the proofs in the article.
