THE LAST PHOTOGRAPH
Case 001: Interview Script and Dialogue Logic
This document defines the player's interview interactions with the four witnesses.
The goal is to make each interview feel like an investigation rather than a sequence of dialogue choices. Witnesses should have consistent knowledge, personal motives, and specific reasons for withholding information.

1. Interview System
Each witness interview has four categories of questions:
Background: Establishes who the witness is and why they attended.
Timeline: Establishes where the witness was at important times.
Subject-specific: Explores the witness's personal connection to the case.
Evidence confrontation: Allows the player to challenge a statement using discovered evidence.
The player should be able to revisit witnesses after discovering new evidence.
Dialogue rules
A witness's basic account should remain consistent across repeated questions.
A witness may become more defensive when asked about a sensitive subject.
Evidence-based questions should unlock only after the player finds the relevant clue.
A witness should not confess simply because the player selects an aggressive dialogue option.
A witness can admit one secret while continuing to conceal another.
Suggested Python structure
class Witness:
    def __init__(self, name, background, personality,
                 secrets, statements):
        self.name = name
        self.background = background
        self.personality = personality
        self.secrets = secrets
        self.statements = statements

    def answer_question(self, question_id, evidence_found):
        # Return an answer based on the question,
        # the witness's knowledge, and available evidence.
        pass
Use question IDs rather than relying entirely on dialogue text. This makes the interview system easier to organize and test.

2. Victoria Whitmore
Interview purpose
Victoria should initially appear suspicious because she argued with Arthur and had a personal interest in preventing the announcement.
Her interview reveals that she concealed her involvement in questionable art transactions. However, her statements do not place her at the scene during the murder.
Q1 — Why were you here tonight?
Player: "Why did your father invite you?"
Victoria: "He said he had found something connected to the old collection. He was being unusually dramatic about it. I assumed it was another attempt to control the family's reputation."
Purpose: Establishes her relationship with Arthur and the announcement.
Q2 — What was your relationship with your father like?
Player: "Were you close to Arthur?"
Victoria: "Not particularly. We understood each other professionally, sometimes. Personally? No. He had a habit of deciding what everyone else was allowed to know."
Purpose: Establishes tension without revealing her secret immediately.
Q3 — Did you argue with him?
Player: "I heard you argued with Arthur around 8:20 PM. What happened?"
Victoria: "We disagreed about the collection. He wanted to make a public statement. I told him that he was going to damage more than his own reputation."
Purpose: Confirms the argument but leaves its details incomplete.
Q4 — Did you enter the study?
Player: "Did you go into Arthur's study that evening?"
Victoria: "Yes. Briefly. I wanted to see what documents he was preparing. I did not take anything."
Purpose: Reveals that her initial account was incomplete.
Q5 — What did you see on the desk?
Player: "What was on his desk?"
Victoria: "Several folders. A framed photograph. An envelope. I did not read everything."
Purpose: Establishes that the photograph was present before the murder.
Q6 — Did you touch the photograph?
Player: "Did you handle the framed photograph?"
Victoria: "No. I looked at it, but I didn't remove it."
Purpose: Helps establish the photograph's earlier presence without proving who later removed it.
Q7 — What were you afraid Arthur would reveal?
Player: "You seemed worried about his announcement. Why?"
Victoria: "Because the collection is not as clean as the public believes. Some transactions were poorly documented. I helped arrange one sale. I did not know the full history at the time."
Unlock: After finding E09 or establishing that the family had questionable transactions.
Purpose: Reveals her personal secret.
Q8 — Did you kill Arthur?
Player: "You had an argument with him, and you had a reason to stop the announcement."
Victoria: "I had a reason to be angry with him. That is not the same as killing him. I left the study long before he was found."
Purpose: Allows the player to distinguish motive from opportunity.
Victoria's final position: She admits to concealing information about the collection but maintains that she did not kill Arthur.

3. Daniel Cross
Interview purpose
Daniel's interview should be the most carefully constructed. He is polite, controlled, and evasive.
His initial statements should sound reasonable. The player must discover contradictions and confront him with evidence.
Q1 — How long have you worked for Arthur?
Player: "How long were you employed by Mr. Whitmore?"
Daniel: "Twelve years. I managed his appointments, correspondence, and much of the administrative work connected to the collection."
Purpose: Establishes his access and familiarity with the estate.
Q2 — Why were you invited tonight?
Player: "Why did Arthur want you here?"
Daniel: "He needed assistance organizing some documents. I assumed it was related to the announcement."
Purpose: Gives a plausible reason for his presence.
Q3 — What was Arthur planning to reveal?
Player: "What did you know about the photograph?"
Daniel: "Very little. Mr. Whitmore was private about these matters. I knew he had been reviewing old records, but he did not explain what he intended to show."
Purpose: Daniel avoids acknowledging the photograph's importance.
Q4 — When did you last see Arthur?
Player: "When was your last conversation with him?"
Daniel: "Earlier in the evening. I delivered some paperwork. I returned to the library afterward."
Purpose: This is intentionally incomplete. Daniel does not mention the 9:05 PM meeting.
Q5 — Did you enter the study at 9:05 PM?
Player: "Arthur's appointment notes show a private meeting with you at 9:05 PM."
Daniel: "Yes. I had forgotten the exact time. We discussed some administrative matters. The conversation was brief."
Unlock: E06.
Purpose: Forces Daniel to acknowledge the meeting.
Q6 — What were the documents?
Player: "What did you bring him?"
Daniel: "Routine collection records. Nothing unusual."
Purpose: Daniel continues to minimize the meeting.
Q7 — Did you handle the photograph frame?
Player: "Did you touch the framed photograph on Arthur's desk?"
Daniel: "No. I had no reason to handle it."
Purpose: Establishes a claim that can later be challenged.
Q8 — Your father's name appears in the old ledger.
Player: "Peter Cross appears in the 1998 inventory records. What was his involvement?"
Daniel: "My father worked in administration. He was responsible for paperwork, not the movement of paintings. I don't see why his name is relevant."
Unlock: E08.
Purpose: Daniel attempts to minimize his father's role.
Q9 — What about your recent transactions?
Player: "These records connect you to private transactions using questionable provenance references."
Daniel: "Those documents are being taken out of context. Private art transactions are complicated. Mr. Whitmore understood that."
Unlock: E09.
Purpose: Establishes his motive and increases pressure.
Q10 — The frame contradicts your statement.
Player: "You said you never handled the frame. The evidence indicates that you did."
Daniel: "I worked in that study for twelve years. My fingerprints could be anywhere. That proves nothing."
Unlock: E10.
Purpose: Daniel gives a plausible objection. The clue is not enough by itself; the player must connect it to his false timeline and motive.
Q11 — Why did Arthur want to expose you?
Player: "Arthur had discovered your transactions. He was going to reveal them alongside the old records."
Daniel: "He was threatening to destroy my career over documents he barely understood."
Unlock: E06 + E09 + the relevant historical evidence.
Purpose: Daniel reveals that Arthur's announcement directly threatened him.
Q12 — Final confrontation
Player: "You entered the study at 9:05 PM. You had a reason to silence Arthur. You handled the photograph frame, then claimed you had not. The photograph disappeared during the same period."
Daniel: "You have a collection of coincidences. Nothing more."
Player: "The records connect your father to the original operation. Your transactions reuse the same false provenance references. Arthur had discovered the connection. You removed the photograph because it could expose you."
Daniel: "You don't understand what that photograph would have done."
Player: "Then tell me."
Daniel: "He was going to put everything on me. My father had built that system. Arthur helped him maintain it. And now Arthur wanted to pretend he was the one who had finally found the courage to tell the truth."
Player: "So you killed him."
Daniel: "I wanted him to stop. I didn't intend for it to happen like that."
Purpose: Daniel's admission should only be available after the player has gathered sufficient evidence and correctly identifies the major contradictions.
Daniel's final position: He admits that he confronted Arthur and killed him, but tries to shift responsibility to his father and Arthur.

4. Thomas Reed
Interview purpose
Thomas should initially appear suspicious because he has a personal connection to Edmund and wants the missing photograph.
His secret is emotionally important, but it does not make him the murderer.
Q1 — Why were you invited?
Player: "What brought you to Whitmore Estate?"
Thomas: "I was hired to photograph parts of the collection. Arthur wanted a record of some of the older pieces."
Purpose: Establishes his professional reason for being there.
Q2 — Did you know Edmund Vale?
Player: "Did you know Edmund Vale?"
Thomas: "Only through his work. I know his photographs."
Purpose: Thomas avoids his personal connection.
Q3 — Why were you interested in the negatives?
Player: "Why were you examining Edmund's photographs?"
Thomas: "Because they were important photographs. I wanted to understand how he documented the collection."
Purpose: Establishes his curiosity without revealing the truth.
Q4 — You are connected to Edmund.
Player: "Your mother's letter mentions Edmund. Why did you hide this?"
Thomas: "Because I knew what would happen if I told Arthur. He would have thrown me out before I could see anything."
Unlock: Evidence from Thomas's letter, or a related document found in the photography room.
Purpose: Reveals his identity as Edmund's son.
Q5 — What did your father leave behind?
Player: "What do you know about your father's disappearance?"
Thomas: "Not much. I was three. My mother kept one letter from him. He wrote that he had found something dangerous at Whitmore Estate. After that, nothing."
Purpose: Gives the player the personal context.
Q6 — Did you want the missing photograph?
Player: "Would you have taken the photograph if you had found it?"
Thomas: "I wanted to see it. I wanted to know whether it showed my father. But I didn't take anything from Arthur's study."
Purpose: Establishes motive without proving guilt.
Q7 — Where were you around 9:15 PM?
Player: "Where were you when Arthur was killed?"
Thomas: "I was around the photography room. I was looking at the negatives. I remember hearing someone moving in the hallway, but I didn't see their face clearly."
Purpose: Establishes a partial account and introduces a potentially useful observation.
Q8 — Who did you see in the hallway?
Player: "Can you identify the person?"
Thomas: "Not with certainty. I remember someone carrying papers. I thought it was Daniel, but I was distracted."
Purpose: Thomas's recollection is uncertain. Do not treat it as definitive identification.
Q9 — What did you recognize in the negatives?
Player: "Did you find anything important in the old photographs?"
Thomas: "One of the images looked like my father. I couldn't be certain from the negative alone. There was another person with him."
Unlock: E05.
Purpose: Helps direct the player toward Eleanor's role.
Thomas's final position: He admits that he concealed his identity and wanted the photograph, but he did not kill Arthur.

5. Eleanor Shaw
Interview purpose
Eleanor holds the key to the historical mystery. She is not the murderer, but she has concealed an important part of the past for nearly three decades.
Her interview should reveal the 1998 events gradually.
Q1 — Why did you come tonight?
Player: "Why did you accept Arthur's invitation?"
Eleanor: "He said he had found something from the old archive. I wanted to know what he intended to do with it."
Purpose: Establishes her connection to the announcement.
Q2 — Did you know Edmund Vale?
Player: "You worked here in 1998. Did you know Edmund?"
Eleanor: "Yes. He was a photographer. He spent a great deal of time documenting the collection."
Purpose: Establishes their professional connection.
Q3 — What happened in 1998?
Player: "What do you remember about the night Edmund disappeared?"
Eleanor: "There was a great deal of confusion. Mr. Whitmore's father was furious. Documents went missing. People were told not to discuss the matter."
Purpose: Reveals the atmosphere but not her secret.
Q4 — Did Edmund steal the photographs?
Player: "The official story says Edmund stole photographs and fled. Is that true?"
Eleanor: "That was the story the family wanted people to believe."
Purpose: Signals that the official account is false.
Q5 — The photograph shows you with Edmund.
Player: "This negative shows you helping Edmund leave the estate."
Eleanor: "Then Arthur finally found it."
Unlock: E05.
Purpose: Forces Eleanor to acknowledge her role.
Q6 — Why did you help him?
Player: "Why did you help Edmund leave?"
Eleanor: "Because he had discovered what Richard Whitmore was doing. He had evidence. I knew what would happen if Richard found it."
Purpose: Reveals the reason for the escape.
Q7 — What did Peter Cross do?
Player: "The inventory ledger contains Peter Cross's name. What was his role?"
Eleanor: "He handled the records. He knew which paintings had been moved and which documents needed to be changed. Richard gave the orders, but Peter made the paperwork appear legitimate."
Unlock: E08.
Purpose: Connects the historical operation to Daniel's family.
Q8 — What happened to Edmund after he left?
Player: "Do you know where Edmund went?"
Eleanor: "No. He planned to leave and contact people he trusted. I helped him get out of the estate. I never saw him again."
Purpose: Clarifies the limits of Eleanor's knowledge. She does not know whether Edmund survived.
Q9 — Why did you remain silent?
Player: "Why did you never tell anyone?"
Eleanor: "I was afraid. Richard was powerful, and I had helped Edmund. I thought that if I spoke, I would be accused of helping him steal the collection. I told myself that keeping quiet was the safest way to protect the truth."
Purpose: Reveals her moral conflict.
Q10 — Did Arthur intend to tell the truth?
Player: "What did Arthur want from you tonight?"
Eleanor: "He wanted to know whether I would confirm what the photograph showed. He wanted to reveal part of the truth, but I don't think he intended to admit everything he had done."
Purpose: Establishes Arthur's selective confession.
Q11 — Is something wrong? (twist foreshadowing, always available)
Player: "You keep looking at me. Is something wrong?"
Eleanor: "Forgive me. You remind me of someone. A young officer came to the estate after Edmund disappeared. Asked very few questions. Left very quickly."
Purpose: An easy-to-skip clue that she half-recognises the detective as DC R. Marsh from 1998.
Eleanor's final position: She admits that she helped Edmund escape and explains the historical operation. She does not know who killed Arthur.

6. Interview Unlock Structure
The player should not receive every question immediately. Evidence discovery should unlock more specific dialogue.
Question
Unlock condition
Ask about the missing photograph
Find E02
Ask about Peter Cross
Find E04 or E08
Ask Eleanor about the escape
Find E05
Ask Daniel about the 9:05 meeting
Find E06
Challenge Thomas's timeline
Find E07
Ask Eleanor about the ledger
Find E08
Confront Daniel about his transactions
Find E09
Challenge Daniel about the frame
Find E10
Final confrontation with Daniel
Gather sufficient evidence across the murder and motive categories


7. Final Confrontation Requirements
The final confrontation should not unlock just because the player has found one suspicious clue.
Require the player to establish three separate elements:
Opportunity
E06: Daniel's 9:05 PM meeting.
Timeline evidence placing the murder during or shortly after that meeting.
Motive
E09: Daniel's questionable transactions.
E04 or E08: Connection to the historical records and his father's role.
Concealment
E02 and E03: The photograph was recently removed.
E10: Daniel handled the frame.
Daniel's denial or incomplete account.
When the player has enough evidence, the confrontation option becomes available.

8. Suggested Final Player Submission
At the end of the game, the player should complete four deductions:
Identify the murderer: Select one of the four witnesses.
Identify the motive: Select the explanation best supported by the evidence.
Reconstruct the murder: Arrange the major events in chronological order.
Explain the 1998 mystery: Identify what the photograph proves and what Eleanor concealed.
Correct solution
Murderer: Daniel Cross.
Motive: Prevent Arthur from exposing Daniel's fraudulent transactions and their connection to his father's historical role.
Murder sequence: Daniel entered the study at 9:05 PM, argued with Arthur, killed him at approximately 9:18 PM, removed the photograph and correspondence, and returned to the library.
Historical truth: Eleanor helped Edmund leave the estate in 1998. The official story that he simply stole photographs and fled was false. The photograph also connects the escape to the old art-trafficking records.
Scoring suggestion
Category
Points
Correct murderer
30
Correct motive
20
Correct murder timeline
25
Correct historical reconstruction
15
Evidence-backed explanation
10
Total
100

The player should receive partial credit. Correctly identifying Daniel without supporting the accusation should not receive the same score as reconstructing the full case.

9. Implementation Checklist
Before writing the full interview code:
Create one Witness object for each character.
Give each witness a fixed set of known facts.
Separate facts the witness knows from facts they remember and facts they choose to reveal.
Create question IDs for every interview question.
Store discovered evidence in a list or set.
Make evidence unlock specific questions.
Store whether a secret has been revealed.
Add a final confrontation condition.
Test that the player cannot unlock the final confrontation without sufficient evidence.
Test that repeated questions do not randomly change a witness's answer.
Important scope decision: The first playable version should use fixed dialogue and conditional unlocks. Do not attempt to generate fully dynamic conversations or use an AI model to improvise witness responses. A well-written, branching dialogue system is more achievable and easier to test for this project.

10. Epilogue: The Twist
Plays after the final score is shown, whatever the player scored.
Daniel Cross is led out in handcuffs. The storm has not let up.
The house is quiet. You tell the constable at the door to take a break.
You let yourself back into the study. You haven't looked at the body since you sealed the room.
His chest is moving.
Arthur Whitmore opens his eyes and looks at you for a long moment.
"Marsh," he whispers. "You closed it. In ninety-eight. You signed it."
The photograph was never going to ruin only Daniel.
You pick up a cushion from the chair.
...
Time of death, the report will say, was 9:18 PM.
Case 001: Closed.
Design notes
The epilogue is not interactive. The player has no choice, which is the point: the one account they never questioned was their own.
Scoring is unchanged. The correct solution in Section 8 still names Daniel.
