# Data terms memo (Gate A) — not a legal opinion

Date: 2026-11-30. Question: may bulk historical backend-property JSON retrieved with an Open Plan account be redistributed publicly?

## What was found

- The legacy IBM Quantum End User Agreement URL (`quantum.ibm.com/terms`) now redirects to the platform home page. The upgraded platform's responsibilities guide points to the general Terms and Notices for IBM Cloud. That chain consists of:
  - the IBM Cloud Terms of Use;
  - the IBM Cloud Service Description (i126-6605);
  - the Additional Service Description for the specific service;
  - the applicable IBM Cloud Services Agreement.
- No clause specifically addressing redistribution of backend properties or calibration metadata was located in the material reviewed. These documents were not read in full, and this is a search result, not a conclusion that no such clause exists.
- A third party publishes a large calibration dataset for the same backends under CC-BY-4.0 (Hugging Face `phanerozoic/qiskit-calibration-drift`). That license is asserted by the dataset publisher; it does not establish IBM's permission and does not license our own retrievals.

## Policy (unchanged, conservative)

1. Raw retrieved snapshots stay local and git-ignored.
2. The public artifact contains:
   - retrieval code;
   - manifests and hashes;
   - schemas;
   - the value-free timestamp projection format;
   - derived aggregate tables (audit JSON).

   The audit JSON contains no metric values by construction.
3. Any public release of raw values, and any reuse of third-party data, needs owner approval.

## Options for the owner

- **(a)** Ask IBM Quantum support in writing whether publishing derived aggregates and/or raw backend-property snapshots for research is permitted, and keep the reply with the project records.
- **(b)** Publish only code plus value-free aggregates; anyone reproducing the results re-retrieves the data with their own account.
- **(c)** For any value-level replication, use the third-party CC-BY-4.0 dataset as an external source, citing it and noting that its license is the publisher's assertion.

Gate A remains open until the owner chooses. Option (b) needs no permission beyond normal account use under the reviewed material, but that is a reading, not legal advice.
