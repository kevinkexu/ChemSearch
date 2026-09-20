# ChemSearchQA

A benchmark for the combined search-and-read workflow: retrieve the right paper from a local
collection, then answer a question about it and point at the passage that supports the answer.

| File | Rows | Contents |
| --- | --- | --- |
| `corpus.jsonl` | 500 | One row per paper in the collection: `paper_id`, `is_target`, `title`, and `doi` for the 39 target papers. |
| `questions.jsonl` | 178 | `query_id`, the `paper_id` the question is about, the `question`, and a `reference_answer`. |
| `annotations.jsonl` | 186 | The passage that supports each answer, located by `paper_id`, `page_start`, `page_end` and `section_path`. |

Every question is about one of the 39 target papers. The other 461 papers are distractors, drawn
to be lexically similar to the targets so that retrieval is not trivial.

## What is not here, and why

**The papers themselves.** They are published under subscription licences that do not permit
redistribution, so this directory contains no paper text, no PDFs, and no extracted passages.

This is also why `annotations.jsonl` gives a location rather than a quotation. Once you have a
paper, the page number and section path identify the supporting passage inside it.

## Assembling the corpus

The 39 target papers carry DOIs and can be resolved directly. The 461 distractors are identified
by title; look them up through your institution's library or a bibliographic service such as
Crossref. In a spot check of 20 distractor titles, Crossref returned the correct record for 18,
so expect to confirm a minority of them by hand.

Two caveats are worth stating plainly. Publishers occasionally revise an article after
publication, and a PDF obtained today may not paginate exactly as the copy we indexed. Retrieval
scores therefore depend on the corpus you assemble and may differ slightly from the published
numbers. The question answering and citation measures are less sensitive to this, because they
are computed with the target paper supplied.

## Reproducing the evaluation

The pipeline that produced the published numbers is the `ChemSearch` system in the parent
directory. Index your assembled corpus with `./chemsearch index`, then run the questions in
`questions.jsonl` through the search and answering steps. Citation recall is computed by mapping
each annotation onto the indexed passage that covers it.

## Licence

This directory is licensed under
[Creative Commons Attribution-NonCommercial 4.0 International](https://creativecommons.org/licenses/by-nc/4.0/)
(CC BY-NC 4.0), whose full text is in `LICENSE` here. **This differs from the MIT licence that
covers the rest of the repository.**

The source papers were obtained for non-commercial academic research, and the non-commercial
clause keeps the derived questions, reference answers and annotations on the same footing. Titles,
DOIs, page numbers and section paths are factual records and are not claimed as our work. The
papers themselves remain the property of their publishers and are not distributed here.
