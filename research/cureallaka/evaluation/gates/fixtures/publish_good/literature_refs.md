<!-- Clean-fixture, added 2026-09-21. Every string here is a real-world citation shape
     that the gate MUST NOT block. It pins two regex narrowings made on 2026-09-21:

       * fb_numeric_id used to fire on letter-prefixed DOI tails, because its lookbehind
         excluded a preceding digit, dot, slash or dash but not a preceding letter.
       * phone_us used to fire on DOI page ranges, which are shaped like a US number.

     If either lookbehind is widened again, this file starts blocking and the
     "a clean aggregate export should pass" arm of test_gate_privacy.sh fails. -->

# Reference shapes that are citations, not identifiers

| Shape | Example |
|---|---|
| DOI, letter-prefixed numeric tail | doi:10.1017/S1092852912000107 |
| DOI, publisher-prefix tail | 10.1056/NEJM199801223380401 |
| DOI, second publisher-prefix tail | DOI:10.1056/NEJM199211263272204 |
| DOI, page range in the suffix | 10.1128/AAC.46.3.716-723.2002 |
| DOI, alphanumeric tail | DOI:10.2174/1570159X14666161208153644 |
| DOI, zero-padded article id | 10.1097/01.NMD.0000000000207912 |

These are literature identifiers. None of them is a profile id and none of them is a
telephone number, and a gate that blocks on them teaches its operators to ignore it.
