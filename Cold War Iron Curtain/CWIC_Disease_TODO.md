# Disease framework to-do

- [ ] Add dengue and yellow fever outbreak start events using their historical state eligibility. Once outbreak burnout works, consider a small May 1949 yellow fever seed in Cape Coast (1394) based on Gold Coast reports. Use dated events for the 1949–50 dengue reports when the location and timing are established.
- [ ] Add the historical chikungunya outbreak in southern Tanganyika in 1952–53. Use Lindi (1197) for the Makonde Plateau event. For later historical outbreaks, use date gates for the other eligible states in Africa and Asia.
- [ ] Add outbreak duration and burnout for all three diseases. When an event starts, write state burden and healthcare demand and set `cwic_state_has_other_diseases`. On resolution, clear or zero both disease records so the existing monthly rollup removes their contributions.
- [ ] Test outbreak activation and cleanup through the existing monthly state loop, including after state ownership changes.
- [ ] Add natural burnout for the May 1949 cholera seeds and start and resolution events for cholera and typhoid. Use the existing eligibility flags for historical event placement, and keep future countermeasures tied to the shared disease pulse.
- [ ] Add the 1961 seventh cholera pandemic event in Sulawesi Selatan (853), using `cwic_cholera_seventh_pandemic_anchor`. Add regular cholera eligibility to additional states as later pandemic events reach them. Keep eligibility separate from active burden.
- [ ] Add the 1949 Bristol typhoid event in South West England (123) when its timing is established.
- [ ] Add TB control and treatment to the persistent burden model. Review provisional starting tiers against historical regional data.
- [ ] Add seasonal influenza starts and burnout, including for the May 1949 seeds. Add a dated 1957 pandemic event and allow influenza eligibility to expand beyond the historical starter flags.
- [ ] Add smallpox outbreak resolution, vaccination campaigns, and an eradication path. Review representative May 1949 seeds as better state-level records are available.
- [ ] Add polio outbreak resolution, separately tracked lasting disability, and a vaccination milestone for 1955. Add the documented later-1949 Victoria outbreak as a dated event.
- [ ] Add recurrent measles waves and burnout, then a vaccination milestone for 1963. Let both childhood diseases gain new eligible states during play.
- [ ] Add dated historical outbreak events for Bundibugyo Ebola, Marburg, and Zaire Ebola using their eligibility flags. Connect their active burden and healthcare demand to the existing national rollup before enabling the events.
- [ ] Defer the final disease batch until the rest of the roster is implemented. This batch includes anthrax, plague, tularemia, brucellosis, rinderpest, and crop rust.

Eligibility is stored as `cwic_<disease>_outbreak_eligible`. It does not contribute to active burden, severity, or healthcare demand.
