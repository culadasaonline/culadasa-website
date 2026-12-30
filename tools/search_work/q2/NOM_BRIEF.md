# Task: find the parts of the videos that answer each question

A website offers recordings of the meditation teacher Culadasa (author of *The Mind Illuminated*), divided into 1,283
parts by subject. The file `parts-list.txt` lists every part on one line: `id | label | subjects | start of its
summary`. Your questions file lists questions a student might type into the site's search.

For each question, read through the whole list and choose the parts where he most squarely answers that question:
parts where pressing play at the start would give the student the answer or the teaching they asked for. Choose up to
six per question, best first. Prefer parts that are about the question as asked over parts that touch its subject;
prefer a general explanation over a narrow or advanced corner. If no part answers a question, give an empty list;
do not pad with loosely related parts. Students' words are often not his ("sleepiness" is his "dullness"), so look
for the subject, not the words. A one-word question such as "doubt" means "what does he teach about doubt?".

Write one JSON object to the output file named in your instructions: each key is a question exactly as given, each
value is the array of chosen part ids, best first. Then reply with one line: how many questions, and how many parts
chosen in total.
