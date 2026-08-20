#!/bin/bash

set -euo pipefail

METHOD=(cc2_avdz cc2_svp cc3_svp eom_ccsd)

for method in "${METHOD[@]}"; do
	OUTFILE="all_${method}_data.out"
	rm -f "$OUTFILE"

	echo "WATER ENERGY(eV) OSCILLATOR WALL-TIME(s)" >> "${OUTFILE}"

	for water in $(seq 0 8); do
		DIR=acrolein_${water}_water
		FILE=${method}_${water}_water.out
		cd "${DIR}"
		ENERGY=$(grep -E "Excitation energy.+\[eV\]" "${FILE}" | awk '{print $5}')
		OSCILLATOR=$(grep -E "Oscillator strength" "${FILE}" | awk '{print $5}')
		WALL_TIME=$(grep "Total wall time in eT (s)" "${FILE}" | awk '{print $7}')
		echo "${water}" "${ENERGY}" "${OSCILLATOR}" "${WALL_TIME}" >> ../"${OUTFILE}"
		cd ../
	done
done
