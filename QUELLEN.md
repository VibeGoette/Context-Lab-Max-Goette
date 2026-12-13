# Daten, Methoden und Modelle

Die Berichte zeigen zusammengefasste Ergebnisse. Die Skripte erzeugen die Versuchstabellen lokal. Die externen Texte, Annotationen und Gewichte werden lokal nachgeladen. Die jeweiligen Nutzungsbedingungen stehen bei den Anbietern.

## Gesprächsdaten

- Zhong et al. (2021). [QMSum](https://aclanthology.org/2021.naacl-main.472/). [Originaldaten](https://github.com/Yale-LILY/QMSum). Für V4 die spezifischen Fragen der Abschnitte test und train.
- Kim, Cho und Na (2023). [ExplainMeetSum](https://aclanthology.org/2023.acl-long.731/). [Datensatz, Stand d845931](https://github.com/hkim-etri/ExplainMeetSum/tree/d8459311a6578cd438a785bf19dd2fa757ade1c5). V4 verwendet die als CES markierten Einheiten pro spezifischer Frage. Die peripheren Belege PES bleiben außen vor.
- Zang et al. (2020). [MultiWOZ 2.2](https://aclanthology.org/2020.nlp4convai-1.13/). [Daten](https://github.com/budzianowski/multiwoz/tree/master/data/MultiWOZ_2.2). V3 prüft unter anderem die Zuordnung von Wochentagen.
- Rastogi et al. (2020). [Schema-Guided Dialogue](https://github.com/google-research-datasets/dstc8-schema-guided-dialogue). Nur Archivversuche in V3.

## Methoden und Modellkarten

- Robertson und Zaragoza (2009). [The Probabilistic Relevance Framework. BM25 and Beyond](https://doi.org/10.1561/1500000019).
- Cormack, Clarke und Buettcher (2009). [Reciprocal Rank Fusion](https://doi.org/10.1145/1571941.1572114).
- [Sentence Transformers, all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2). V3 bewertet Textähnlichkeit. V4 verwendet das Modell zusätzlich als eigenständige Suchmethode.
- [Qwen2.5-1.5B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF), Q4_K_M. [FLAN-T5-base in ONNX](https://huggingface.co/Xenova/flan-t5-base) in V3.
- [I-JEPA](https://arxiv.org/abs/2301.08243), [LittleBit](https://arxiv.org/abs/2506.13771) und [RAPTOR](https://arxiv.org/abs/2401.18059) dienten als Ausgangspunkte der kleinen Textversuche. Die Experimente sind vereinfachte Adaptionen. Es wurden keine fremden Implementierungen dieser drei Verfahren übernommen.
