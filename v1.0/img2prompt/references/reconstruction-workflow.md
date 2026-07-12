# Reconstruction Workflow

Choose the route that gives the user the most structural control available.

## 1. Text-to-image only

Use when the target generator cannot receive the reference image.

- Make composition, pose, camera, and lighting explicit in the prompt.
- Match the reference aspect ratio before changing minor details.
- Treat the first result as a composition test, not a finished reconstruction.

## 2. Image reference / image-to-image

Use when the target generator can accept the reference image.

- Recommend it whenever high visual similarity matters more than novelty.
- Preserve the reference's crop, aspect ratio, and subject placement.
- Use a conservative transformation strength when the aim is fidelity; increase it only to repair style or detail drift.
- Keep the prompt focused on details that must be preserved or corrected. Do not describe an unrelated new scene.

## 3. Local structure controls

Use only when the user already has a compatible local workflow.

- For pose mismatch, prioritize pose or skeletal guidance.
- For composition and silhouette mismatch, prioritize edge, line, depth, or layout guidance.
- For identity or style drift, prioritize a reference-image or style-preservation method supported by the user's setup.
- Do not name a specific node, extension, or control syntax unless the user identifies their toolchain.

## 4. First-pass diagnosis

After a result exists, compare it in this order:

1. layout and crop;
2. pose and silhouette;
3. lighting and palette;
4. style and materials;
5. accessories and small details.

Change one priority group at a time. Do not rewrite the entire prompt to fix a small accessory.

## 5. Similarity limits

Prompting cannot reliably reproduce exact identity, typography, complex logos, or pixel-level arrangement. Say this plainly and recommend an image-reference, local-control, or manual-editing route when those details are essential.
