MOLECULE_S1=(Benzothiadiazole Benzoxadiazole BF Borole Carbon_dimer Carbon_trimer CCl2 CClF CF2 Cyanoformaldehyde Cyclopropene Formylfluoride Hydrogen_peroxide HCCl HCF Hydrogen_chloride HPS HSiF Methanimine Methyl_hydroperoxide Pyridinium SiCl2 Streptocyanine-C1 Tetrazine Thioformaldehyde-S-oxide)

MOLECULE_S2=(Aza-naphthalene Benzothiadiazole Benzoxadiazole Cyclopentadienone Cyclopropene Methyl_hydroperoxide Pyridinium Thioformaldehyde-S-oxide)

MOLECULE_S3=(Aza-naphthalene Borole)

PROJECT=(cc2_svpd cc3_svpd cc2_avtz)

QUEST_DIR="../raw_json_from_quest"

for project in "${PROJECT[@]}"; do
	OUTPUT="all_${project}_data.out"
	TMPFILE=$(mktemp)

	echo "MOLECULE STATE TYPE ENERGY(eV) OSCILLATOR" > "${OUTPUT}"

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
			quest_file="${QUEST_DIR}/${molec}.json"

			ENERGY=$(grep -E 'Excitation energy.+\[eV\]' "${file}" | awk '{print $5}' | sed -n "${state}p")
			OSCILLATOR=$(grep -E 'Oscillator strength' "${file}" | awk '{print $5}' | sed -n "${state}p")

			if [[ "${molec}" == "Methyl_hydroperoxide" ]]; then
			TRANSITION="nsi"

			else
			TRANSITION=$(grep -F '"Type":' "${quest_file}" | awk -F'[ ,]+' '{gsub(/"/, ""); print $3}' | sed -n "${state}p")
			
			fi

			echo "${molec} S${state} ${TRANSITION} ${ENERGY} ${OSCILLATOR}" >> "${TMPFILE}"

		done
	done

	sort "${TMPFILE}" >> "${OUTPUT}"
	rm "${TMPFILE}"
done

