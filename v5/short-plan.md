# Follow-up after inspecting the coverage ceiling

13 December 2026. All 67 test questions whose complete evidence needs more than four 128-word blocks have at most 512 evidence words. Based on that observation, halve the block length to 64 and double the number retrieved to eight. Keep all other V4 weights, tokenization, tie handling and chronological rendering fixed. The short-block method has no access to evidence labels. The metadata and number of separators can change, so the generator budget is matched in transcript words only.

Compare 8 × 64 with 4 × 128 for the enhanced rule, on both existing splits. Primary contrast is the paired change in mean full-sentence coverage. Report coverage of at least one, all, and the complete-evidence capacity separately. Recheck the 243 eligible test questions with the original FLAN prompt and automatic metrics, even if retrieval is worse. This is post hoc and does not change V4. No selection of other widths after inspection.
