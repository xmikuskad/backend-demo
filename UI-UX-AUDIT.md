# Desktop UX review

Review target: the synthetic backend sprint player. The canvas is the presentation; no dashboard, permanent sidebar, or duplicate view. Desktop at 1280×720, 1440×900, and 1920×1080 is the priority. Horizontal scrolling is intentional when a wide process would otherwise make text unreadable.

| Finding | Change | Regression check |
| --- | --- | --- |
| At start the canvas looked blank, and Play and Next had the same icon. | Add a short, transient start hint and a labelled Play/Pause control. | Start remains at zero, no unreached steps or outcomes are exposed, and Space starts the player. |
| At 1280px one comparison column could start off-screen; a wide flow made scrolling undiscoverable. | Scale lane minima on desktop, preserve a readable floor, and show a horizontal-scroll hint only on overflow. | Both headings fit in the eight-participant desktop example. A twelve-participant stress example remains scrollable by keyboard. |
| Switching to the last scenario could scroll the entire picker, hiding search/filter controls. | Scroll only the scenario results and preserve selected row and keyboard focus. | Reopen with scenario 50 selected, keep search in view, and restore trigger focus on Escape. |
| Fifteen immediate alternatives pushed the selected branch below the visible part of the detail. | Put the selected edge first, allow alternatives to wrap and scroll, and keep the graph overview separate and temporary. | Chosen edge is highlighted and first, shared nodes render once in the overview, and closing preserves the playback cursor. |
| End might stop with the final result below the viewport; Reset could leave the canvas scrolled down. | Bring the outcome into view after the final tick, reset vertical scroll at step zero, keep cursor behavior unchanged. | Outcomes do not render early; final outcome is visible above the desktop controls; Reset returns to the top. |
| Generic selector names did not tell keyboard and assistive-technology users what was selected. | Include selected feature/scenario in the accessible name, name the scrollable canvas and give the slider its full value text. | Focus stays usable through scenario selection, overlays, playback and resizing. |

Also reviewed the field diff, integration mapping, source-vs-runtime wording, removed/reordered calls, missing vs null vs unknown values, invalid input and stress data. The Chromium suite is the executable record; screenshots are retained in the Actions artifact. The review does not certify screen-reader speech on a real device, Safari, Firefox, or mobile layouts.
