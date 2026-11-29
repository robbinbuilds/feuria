// The "About" page of the game: the one place that steps outside the story and says what Feuria is.
// It names real things, so it is kept apart from everything the people of Feuria say.
import { names as N } from '../names.ts';

export const about = {
  title: `About ${N.world}`,
  spoiler: `This page says what ${N.world} really is. If you would rather find that out by playing, close it and come back later.`,
  photo: { src: '/about/robbin-and-teo.jpg', caption: 'Robbin and Teo, on their way to the Big Berlin Hack, November 2026' },
  logic: { href: '/logic.html', text: 'See how it works: every rule, number and model call on one canvas' },
  sections: [
    { head: 'Why we made this', paragraphs: [
      `${N.world} was made in one hackathon weekend by Robbin and Teo. It began with a book: "Europe 2031" (in Dutch, "Als Europa verliest"), a scenario of how Europe could slide into irrelevance if it keeps underestimating how fast artificial intelligence moves, and of what it would take to change course.`,
      `A scenario on paper is easy to agree with and easy to forget. We wanted to let people live through one. So we rebuilt it as a fantasy world: ${N.world} is Europe, ${N.rivals.ameron} and ${N.rivals.qinara} are the United States and China, ${N.params.aether.toLowerCase()} is AI, and ${N.params.ambio.toLowerCase()} is the collective ambition the book says Europe lacks. Every letter you are sent retells a real fact about Europe today.`,
    ] },
    { head: 'What we wanted to find out', paragraphs: [
      `Two things. First, how far today's AI models can be pushed: letters, outcomes and newspapers written for your game alone, your own typed answers judged fairly, consequences that return seasons later, pictures drawn while you play, and a narrator's voice.`,
      `Second, whether AI can serve as a model for exploring futures. Under the story runs a small model of a society on seven measures. Your choices move them, they move each other, and the AI tells what each change would mean for the people living through it. No two games take the same path, and thousands of simulated games show which ways of governing tend to end well and which do not.`,
      `It is not a forecast. It is a way to think: to feel that standing still is also a choice, that every sensible decision sends a bill later, and that ambition is costly, risky, and the only thing that turns the tide.`,
    ] },
    { head: 'What is underneath', paragraphs: [
      `A rules engine decides every number; the AI only ever writes words and can never change an outcome. Text is written by Google Gemini, drawings by F13 Espresso, the voice by Gradium, and every step of every game is recorded in ClickHouse, which is how the game can tell you what others chose. The art was made by Teo with the same drawing model and his own pixel converter.`,
      `The code, the research behind the letters and a full technical explanation are public: github.com/robbinbuilds/feuria.`,
    ] },
  ],
};
