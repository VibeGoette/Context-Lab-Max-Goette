(* Two-sided sign sensitivity analysis on meetings. Omit ties. *)
signP[w_, l_] := Min[1, 2 Sum[Binomial[w + l, k], {k, 0, Min[w, l]}]/2^(w + l)];
Print[N[{signP[25,6], signP[127,25], signP[13,8], signP[72,26],
         signP[4,3], signP[19,7], signP[94,41]}, 12]];
(* Oracle minus enhanced retrieval, then enhanced minus BM25, ROUGE-L. *)
Print[N[{signP[20,11], signP[14,18]}, 12]];
(* Full-evidence ceilings and decomposition at k = 4 *)
Print[N[{100 {45,176,27,217,67,131,59,73}/243, 100 {189,754,142,941}/1088,
         (176-45)+(243-176)+45, 100 (176-45)/(243-45)},10]];
