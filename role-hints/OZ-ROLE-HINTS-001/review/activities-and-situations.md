# Activity and situation review

The English MASTER baseline was reviewed entry by entry. All 558 activity records and all 658 MC situation records received explicit ordered decisions. Activity records include both the 375 records with no disposition and 183 records already classified BROWSE. There are no activity or situation skips.

Each decision considered the name, description, complete path, group and disposition. All activity descriptions are empty in this baseline; their labels and paths provide the available meaning. The MC situations have individual descriptions, which determine their interpretation. A misplaced group label was not treated as overriding an unambiguous activity name. Existing labels, descriptions and placements were preserved.

The activity review distinguishes finding company, making together, practical assistance, paid services, teaching, discussion and hosting. The first Role reflects the participant's most natural reason to be there. Literal wording such as "Arrange" is not sufficient on its own to make organizing the first Role. The independent semantic QA record documents refinements made after the first pass.

Situations describe an experience or interpersonal dynamic. Experiences and expressing fit many emotional situations; companionship and support fit some, while an abstract philosophical question may naturally support exploring or debating. Fictional and aesthetic situations can support creating. Adult situations were classified from their existing descriptions using the same vocabulary and limits. No eligibility, adult flag, ID, placement or MAINSTREAM membership was changed. Describing an abusive experience can support experiences, seek-help, answers or offer-help; a hint does not authorize or endorse conduct.

The TSV files are explicit first-pass decisions indexed by their position in the corresponding reviewed subset of the baseline. They are evidence of review, not a classifier or a source of defaults. `decisions.json` is the final authoritative mapping, including accepted independent QA corrections.

## Shorthand used in the two TSV files

| Code | Role |
| --- | --- |
| a | looking-for |
| b | seek-help |
| c | answers |
| d | offering |
| e | offer-help |
| f | expertise |
| g | expressing |
| h | opinions |
| i | experiences |
| j | exploring |
| k | learning |
| l | debating |
| m | connecting |
| n | companionship |
| o | networking |
| p | creating |
| q | collaborating |
| r | organizing |

Codes are ordered. No runtime Role IDs are translated, and no hint restricts the allowed Roles.
