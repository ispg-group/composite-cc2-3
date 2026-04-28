MOLECULE_S1=(benzothiadiazole benzoxadiazole bf borole carbon_dimer carbon_trimer ccl2 cclf cf2 cyanoformaldehyde cyclopropene formylfluoride h2o2 hccl hcf hydrogen_chloride hps hsif methanimine methyl_hydroperoxide pyridinium sicl2 streptocyanine_c1 tetrazine thioformaldehyde_s_oxide)

MOLECULE_S2=(aza_naphthalene benzothiadiazole benzoxadiazole cyclopentadienone cyclopropene methyl_hydroperoxide pyridinium thioformaldehyde_s_oxide)

MOLECULE_S3=(aza_naphthalene borole)

METHOD=cc2
BASIS=svpd

PROJECT=(cc2_svpd cc3_svpd cc2_avtz)

for project in "${PROJECT[@]}"; do
	OUTPUT="all_${project}_data.out"
	TMPFILE=$(mktemp)

	echo "MOLECULE ENERGY(eV) OSCILLATOR" > "${OUTPUT}"

	for state in 1 2 3; do
		if [[ ${state} -eq 1 ]]; then
			molecules=("${MOLECULE_S1[@]}")
		elif [[ ${state} -eq 2 ]]; then
			molecules=("${MOLECULE_S2[@]}")
		else
			molecules=("${MOLECULE_S3[@]}")
		fi
	
	
		for molec in "${molecules[@]}"; do
			file="${molec}/${project}.out"

			ENERGY=$(grep -E 'Excitation energy.+\[eV\]' "${file}" | awk '{print $5}' | sed -n "${state}p")
			OSCILLATOR=$(grep -E 'Oscillator strength' "${file}" | awk '{print $5}' | sed -n "${state}p")

			echo "${molec} ${ENERGY} ${OSCILLATOR}" >> "${TMPFILE}"

		done
		
		sort "${TMPFILE}" >> "${OUTPUT}"
		rm "${TMPFILE}"

	done
done

