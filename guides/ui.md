# User interface design

Start with the person using the screen. What are they trying to do, what do they need to know before acting, and how will they recognize the result? Use those answers to decide what deserves space and emphasis. When reviewing an element, ask what the user would lose if it disappeared. This approach draws on [birep’s UI design critique](https://gist.github.com/birep/bb865b2799d3f86d55fde62d7911afbb).

## Give the work room

Choose a layout that supports the task. Someone comparing expenses needs dates, payees and amounts aligned across rows. Someone reviewing a single receipt may need most of the screen for the image. Start with the product’s existing type, colors and controls. Use spacing and headings to show which items belong together. Add a container when its boundary conveys something, such as which settings a Save button affects.

Read headings and controls aloud. Use the terms people use for the work and label actions with their outcome. Cut repeated headings, slogans and hints that merely paraphrase a button. A technical detail earns its place when it changes a decision. For example, knowing who can see an uploaded receipt matters before choosing a file. Use an icon when it makes an action easier to recognize, and give icon-only controls an accessible name.

## Spot the template showing through

A design can look distinctive and still be interchangeable. Cover the logo and read the busiest screen. Could the same layout and copy sell a music app, an invoicing tool and a recipe manager with only the nouns changed? Look for a decision unique to this product and give it the emphasis. A cook following a recipe with wet hands benefits from large step controls. A cook comparing six recipes for dinner benefits from seeing time and ingredients together.

| What shows up on screen | What to try |
| --- | --- |
| A numbered caption above every heading | Remove one and read the page again. “Step 2 of 3” helps someone anticipate a sequence. “04 / WORKSPACE” above “Workspace” can go. |
| A build requirement becomes the headline | Suppose the brief says “parse receipts on-device.” Beside the file picker, “Your receipts stay on this device” can answer a privacy question if that promise holds for the whole flow. The parser’s name belongs in developer documentation. |
| A disabled button says “Choose a file first” | Keep the action label stable as “Import expenses.” Put “Choose a CSV file” on the control that actually lets the user do it. |
| A glowing badge says “Connected” | Disconnect the service. Check when the label changes, what happens to pending work and whether the user can recover. Remove a badge that has no source of truth. |
| Every section has a tinted card, icon and accent | Hide those treatments together. Restore the ones that help someone find a control, group related content or recognize the product. If the main action is still hard to find, change the hierarchy before trying another palette. |

## Show what actually happened

Tie each status to an observable event. In an expense import, choosing a file can show a preview and enable **Import 12 expenses**. A lost response leaves the outcome unknown. If the app can look up the submission, show that it is checking. Once the saved result confirms ten imports and two rejected rows, show those counts and let the user inspect the two rows. Advance a progress counter only when the application can measure that progress.

Use color and motion to draw attention where it changes what someone understands or does. Pair color with a readable label or another discernible cue. Keep progress and outcomes understandable with animation reduced. A persistent offline indicator can matter throughout an editing session if it tells the user their changes are still only on this device.

## Review the shipped screen

Render important states directly with realistic data. For a spacing or copy edit, inspect the affected views and try the nearby controls. Look for clipped content, obscured actions and lost keyboard focus. A design review can be enough. The [Effect UI walkthrough](effect-ui-testing.md) tests one recovery flow and renders four states on demand.

If a visual change breaks a journey, first reproduce the task. A button that moved may still work. A button covered by a fixed toolbar can leave the user stuck. Protect the ability to activate it at the affected width. [Choosing browser assertions](../profiles/web-services.md#choose-what-a-browser-test-observes)

Walk through the task with realistic content at a narrow and a wide supported size. On the import screen, try a long filename, an empty file and a partial import. Can someone find the action, tell which rows were saved and reach the rows that need attention with a keyboard? Watch the transition as well as the final screen. A screenshot of the success state cannot show a premature success message. Use the [interface guide](interfaces.md#frontend) for form validation and error recovery.
