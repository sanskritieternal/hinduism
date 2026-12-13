# Divine deity image collection

## Purpose and source files

Generate one deity illustration at a time in this workspace, following these UTF-8 files:

1. `Divine_Fantasy_Anime_Master_Prompt_V8.0.txt` — authoritative art direction and image quality requirements for every new entry prepared after 24 October 2026. Read the complete file before generation. Use V8.0 alone; do not merge earlier versions or invented overrides. `Divine_Fantasy_Anime_Master_Prompt_V7.1.txt` remains an unchanged historical source for images already prepared under V7.1.
2. `Comprehensive_List_Of_Hindu_Gods_And_Deities.md` — authoritative selection catalogue and its tradition/evidence qualifications. Do not use the `before_revision` file as endorsed reference data.
3. `GENERATION_CHECKLIST.md` — persistent approval state, coverage inventory, queue, and completion evidence.

Do not modify the catalogue or either saved master version when processing an entry; change a master only on the user's explicit request. Read this file and the checklist at the start of each session. Follow any higher-priority instructions and the available imagegen skill.

## Sample approval gate

- Initially generate ONLY one sample: `0001-shiva`, based on section 2.1 Lord Shiva. Use a coherent two-armed seated ascetic depiction with Nandi, rather than combining named manifestations.
- Save its exact submitted prompt, output image, and verification report. Show the sample to the user and wait for explicit approval before generating any other deity.
- The initial request to build this workflow is not approval of the sample. A later clear instruction such as "approved, continue with the rest" opens the gate. Record the user's actual approval and its date in the checklist; never invent approval.
- If revisions are requested, revise this sample and verify it again. Keep the gate closed until the user approves.
- After approval, process the remaining queue autonomously, sequentially, one image per call. Do not ask for routine per-deity approval. Do not generate several deities in one image unless the selected traditional form inherently requires participants.
- This file guides active agent sessions; it does not install a background service or scheduler. If interrupted, save state and resume from the next unfinished entry when execution continues.

## Define and audit complete coverage

Before the post-approval batch starts, read the entire current catalogue and build a persistent inventory in `GENERATION_CHECKLIST.md`. Walk its substantive sections in document order. Record each named deity, distinct named form/avatar, temple manifestation, and separately named sacred being with its source section or anchor. Include grouped members as separate candidates when individually named. Do not invent missing members of numbered traditions.

Assign stable IDs and classify every candidate as `queued`, `alias-of <ID>`, `covered-by <ID>`, `excluded (reason)`, or `blocked (reason)`. Keep the reason and canonical mapping explicit:

- Merge spelling variants and genuine aliases of the same selected depiction; retain distinct iconographic forms as separate images.
- Deduplicate repeated entries in overview tables, quick-reference matrices, indexes, and cross-references. These repeat existing identities and are not extra jobs.
- Abstract metaphysical terms, headings, unnamed collectives, generic categories, sources, and sacred sites alone do not automatically define separate character images. Record their disposition rather than inventing humanoid deities.
- Preserve distinctions between deity, manifestation, sacred animal, attendant, saint, hero, and shared/local tradition. Named sacred beings may be queued with their proper classification; do not relabel them all as gods.
- Do not silently skip difficult or uncertain entries. Research them using relevant primary, institutional, temple, or community sources. Record unresolved items as blocked with the exact missing information.
- Do not equate "all completed" with a hard-coded numerical claim about Hindu deities. Coverage means all eligible entries in this particular source file have documented outcomes.

Record source SHA-256 hashes for the catalogue and active V8.0 master; retain the V7.1 historical hash. If a source changes later, review the diff and update coverage or affected prompts without silently discarding existing work. Previously submitted V7.1 prompts, full-master archives, images, reports and approval remain historical evidence and must not be rewritten as V8.0 artifacts.

## Required folders: catalogue hierarchy, then deity name

Store each deity's artifacts together beneath `output/`, following the heading hierarchy in `Comprehensive_List_Of_Hindu_Gods_And_Deities.md`. Do not put the whole collection into shared flat image/prompt/report folders.

- Build the path from the entry's substantive parent headings in source order, then a folder named for the deity or distinct form. Include the intervening form-group heading when applicable. Do not use the contents or alphabetical index as the folder hierarchy.
- Preserve meaningful section numbers and readable names. Normalize numbered sections to sortable names such as `02-The-Trimurti` and `02.01-Lord-Shiva`. Use hyphens between words; replace Windows-invalid filename characters and slashes with hyphens, collapse repeats, and remove trailing dots/spaces. Do not create accidental extra directories from aliases containing `/`.
- Inside each deity/form folder, create `images/`, `prompts/`, and `reports/`. Use stable ID-based filenames and version suffixes there. Record the full workspace-relative deity folder in the tracker so later sessions reuse it.
- Base Shiva example: `output/02-The-Trimurti/02.01-Lord-Shiva/Shiva/`. Its final image is `images/0001-shiva-v2.png` inside that folder.
- Distinct-form example: `output/02-The-Trimurti/02.01-Lord-Shiva/Primary-Forms-And-Manifestations-Of-Lord-Shiva/Shiva-Nataraja/`. Follow actual source headings rather than inventing groups or putting every deity under Shiva.
- Repeated aliases or cross-references point to the canonical entry's folder; do not duplicate images across category folders. Resolve name collisions using source-qualified form names or stable IDs, without overwriting files.
- Create the deity folder before saving its prompts or image. In the steps below, `<entry-dir>` means that hierarchy-based deity folder, not the workspace root.
- If reorganizing an existing entry, first verify resolved source and destination paths are inside this workspace, move its artifacts without overwriting, and update every tracker/report link. Preserve versions and their contents. Check that all links resolve afterward.

### Authoritative output location and discoverability

- The authoritative image location is `G:\The ES Images\output\<catalogue-heading-hierarchy>\<Deity-Or-Form-Name>\images\`. Name-wise folders are nested under their catalogue headings; they are not direct children of `output/` unless the source hierarchy actually calls for that layout.
- Never save collection images to the legacy flat `output/images/` folder, or prompts/reports to `output/prompts/` and `output/reports/`. These folders may exist and be empty; their existence or emptiness does not establish whether an entry has been generated. Do not create a second flat or alternative name-wise collection to address a visibility question.
- On resume, read the canonical entry's recorded `folder` and `final_image` paths in `deity_inventory.json` and the checklist. Reuse that exact hierarchy-based folder; verify the files on disk before claiming an image exists or is missing. Resolve any tracker/filesystem mismatch explicitly before generating a duplicate or moving artifacts.
- After copying an image from the generation tool's default location, confirm the workspace copy exists and opens at the recorded path. A file remaining only in the tool's generated-images directory does not count as saved collection output.
- In generation progress or completion updates, provide the exact absolute saved image path or its containing `images/` folder, including all intervening headings, so the user can locate it in File Explorer. For several entries, provide the shared absolute parent folder and identify each deity folder and selected filename; also link the updated checklist. When asked where images are, inspect the actual recorded paths and explain the nesting rather than redirecting to `output/images/`.
- Example: `G:\The ES Images\output\02-The-Trimurti\02.02-Lord-Vishnu\Ashta-Bharyas-8-Queens-of-Krishna-And-Ashta-Sakhis\Indulekha\images\0155-indulekha-v2.png`.

## Per-entry generation procedure

1. Select the next queued entry in source order. Skip an already verified image only after confirming its prompt, image, and report still exist. Record `in-progress` before calling generation.
2. Read the deity's source entry and related qualifications. Choose ONE internally coherent traditional form. Write a form plan: tradition, heads/arms/legs, complexion, attire, each hand's object or mudra, pose/support, vahana, and necessary participants. For a humanoid form, plan TWO separately visible feet and readable paths for both legs through natural stance, knee bend, garment shape and contact whenever the traditional form allows. Add a nonempty `feet_visibility` field to the plan JSON stating the exact pose/draping/foot contact; for nonhumanoid or aniconic forms use `N/A` with the specific reason. State exactly which foot must be concealed and why if this is genuinely unavoidable; generic "covered by sari" is insufficient when a suitable pose could show it. Use deity-relative right/left explicitly when assigning hands. Consult reliable sources for unfamiliar or disputed iconography; do not treat general reading pointers as exact prescriptions.
3. Copy the COMPLETE V8.0 master into `<entry-dir>/prompts/<ID>-<slug>.full-master.txt` for new entries. Customize only Section 1 for the selected subject and any specific form/scene requirements; preserve Sections 2–19 in this full archive. Save the exact tool submission separately as `<entry-dir>/prompts/<ID>-<slug>.txt`. The built-in tool rejects prompts over 32,000 characters (the V7.1 sample's full prompt was 46,912). When the archive exceeds the supported limit, derive a faithful V8.0 submission under that limit: retain the full subject/form plan, the visible-feet requirement and requirements from every numbered section, condensing repeated prose without dropping safeguards or changing art direction. Record the limitation and condensation in the report. Otherwise submit the full resolved prompt verbatim. Use written style direction unless the user supplied a designated style reference. Preserve already submitted V7.1 prompts/archives exactly, including an interrupted entry; make any V8.0 revision a new version with its own exact prompt and archive rather than overwriting the V7.1 files.
4. Generate ONE original illustration with the built-in image generation tool, using one call per image. Never silently switch to API/CLI, another model, or paid external tools. If the tool is unavailable, record the blocker; request a fallback only if needed under the imagegen skill.
5. Follow V8.0: square 1:1, target 2000 × 2000 where supported, preferred PNG; complete chosen pose, both feasible humanoid feet and important attributes with margins; no text, watermark, logo, or border. Preserve ornate drawn 2D anime rendering across deity, animals, and environment. Keep each deity and scene distinctive. Natural modest clothing and coherent traditional pose take priority over bare skin; feet may be clothed or sandaled.
6. Copy the generated file into `<entry-dir>/images/<ID>-<slug>.png` when genuinely PNG. Preserve the actual extension if another format is returned. Record actual dimensions and format. Never claim target resolution was achieved without checking it; do not silently resize or mislabel an image. Keep originals and use `-v2`, `-v3`, etc. for revisions.
7. Open and visually inspect the saved image. Use the checklist below and V8.0 Section 18 for V8.0 entries; use V7.1 for historical entries. Record concrete observations, not blanket assertions. Check both feet and separate leg paths explicitly on new humanoid images. Natural concealment is valid only when the form or support genuinely requires it, with the specific reason recorded; unseen anatomy cannot be directly verified.
8. If a material defect or avoidable hidden foot is found, make a targeted image edit or regenerate using the image tool; retain identity, intended form, modesty, and genuinely necessary concealment. Save each revision and its exact prompt. Make up to three total attempts per entry before recording `needs-review` and the remaining defect, then continue other queued entries after the gate is open. Never mark a failed image verified just to progress.
9. Save `<entry-dir>/reports/<ID>-<slug>.md` and update the checklist immediately. A finished tool call alone is not verification. Distinguish `generated`, `needs-review`, `verified`, and user approval.

## Required verification checklist for every image

Use `[x]` only for a checked pass, `[ ]` for unfinished work, and `N/A (reason)` for inapplicable checks. Note actual observations and any limitations.

- [ ] Correct selected identity and coherent traditional form; source section recorded.
- [ ] Appropriate complexion, age, facial character, attire, markings, and sacred attributes.
- [ ] Intended head/arm/leg counts stated; visible connections and plausible concealed continuations reviewed without claiming to see hidden anatomy.
- [ ] For humanoid forms prepared with V8.0, both feet visibly distinguishable and two separate leg paths readable, or N/A with the exact tradition/form/support reason that makes a foot invisible. Avoidable concealment is a failed check requiring revision.
- [ ] Visible hands, fingers, grips, mudras, joints, proportions, and object intersections checked.
- [ ] Pose, pelvis, weight, support, garment draping, and contact are coherent.
- [ ] Vahana/participants appropriate; animal anatomy, scale, contact, and separation checked, or N/A explained.
- [ ] Crown/head, whole chosen pose, garment silhouette, essential objects, and principal animal framed with margins.
- [ ] Consistent drawn 2D anime style, fine contours, soft painted depth, rich materials, and illustrated animals/backgrounds.
- [ ] Meaningful scene, distinctive expression/composition, coherent light and palette, readable focal point.
- [ ] No visible text, watermark, logo, border, accidental crop, or material structural defect.
- [ ] Actual saved file opens; square dimensions and true format checked; target-size limitations recorded.
- [ ] Exact submitted prompt, final image, generation method, revision history, and review report saved and linked in the tracker.
- [ ] Artifacts are inside the named deity/form folder under the source heading hierarchy; tracker and report links resolve.

## Resume and final audit

Keep files within this workspace. Never overwrite or delete user inputs or previous outputs. When a call fails or a session stops, persist the latest status and error; reconcile any `in-progress` record against actual output before retrying.

Version transition on 24 October 2026: `0191-kushmanda` v1/v2 remain historical V7.1 attempts; v3 was prepared and verified under V8.0, with its own versioned prompt/archive and both feet visible. Do not relabel or overwrite the earlier V7.1 artifacts. For current progress and the next queued entry, read `GENERATION_CHECKLIST.md` and `deity_inventory.json`, then verify the canonical folder and files before generation. Continue all newly prepared entries with V8.0 and record any form-specific foot concealment honestly.

At the end, reconcile the inventory with all source sections and the filesystem: every eligible distinct entry must map to a verified image and report, every alias/exclusion needs a reason, no duplicate jobs, no missing files, no orphan finals, and no unresolved queued/in-progress/blocked/needs-review entries. Report totals by status and list exceptions honestly. Claim the collection complete only when this audit passes. Do not present sample approval as approval of every later image.
