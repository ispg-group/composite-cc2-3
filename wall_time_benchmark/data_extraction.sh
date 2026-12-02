#!/bin/bash

set -euo pipefail

cd "$(dirname "$0")"

# Method name used in the eT output file names -> name used in the data file
declare -A OUTNAME=(
	[cc2_avdz]=cc2_avdz
	[cc2_svp]=cc2_svp
	[cc3_avdz]=cc3_avdz
	[cc3_svp]=cc3_svp
	[eom_ccsd]=eom_ccsd_avdz
)
METHOD=(cc2_avdz cc2_svp cc3_avdz cc3_svp eom_ccsd)

# Print the value in field $3 of the single line in file $2 matching regex $1.
# Fail if there is not exactly one matching line.
extract() {
	local pattern=$1 file=$2 field=$3
	local matches
	matches=$(grep -E "${pattern}" "${file}" || true)
	local count
	count=$(printf '%s' "${matches}" | grep -c '' || true)
	if [[ ${count} -ne 1 ]]; then
		echo "ERROR: expected 1 match for '${pattern}' in ${file}, found ${count}" >&2
		exit 1
	fi
	awk -v f="${field}" '{print $f}' <<<"${matches}"
}

for method in "${METHOD[@]}"; do
	OUTFILE="all_${OUTNAME[$method]}_data.out"
	rm -f "$OUTFILE"

	echo "WATER BASIS ENERGY(eV) OSCILLATOR WALL_TIME(s)" >> "${OUTFILE}"

	for water in $(seq 0 8); do
		FILE=acrolein_${water}_water/${method}_${water}_water.out
		if [[ ! -f ${FILE} ]]; then
			echo "WARNING: ${FILE} not found, skipping" >&2
			continue
		fi
		BASIS=$(extract "Number of atomic orbitals:" "${FILE}" 5)
		ENERGY=$(extract "Excitation energy.+\[eV\]" "${FILE}" 5)
		OSCILLATOR=$(extract "Oscillator strength" "${FILE}" 5)
		WALL_TIME=$(extract "Total wall time in eT \(s\)" "${FILE}" 7)
		echo "${water}" "${BASIS}" "${ENERGY}" "${OSCILLATOR}" "${WALL_TIME}" >> "${OUTFILE}"
	done
done
