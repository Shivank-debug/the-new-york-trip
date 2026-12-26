/** Every word a visitor can read lives here. Change names, jokes and captions in this one file. */
export const NAMES = { him: 'Shivank', her: 'Krishna', painter: 'The Painter' } as const;

export const OPENING = {
  hint: "Someone has a plan, and you're in it…",
  prompt: 'Tap to open.',
  addressed: `To ${NAMES.her}`,
  resume: 'Continue trip',
  restart: 'Start again',
};

export const LETTER = {
  greeting: `Hey ${NAMES.her},`,
  lines: [
    "I've been thinking about something.",
    "You know how everyone keeps saying “we should go somewhere” and then nobody ever does?",
    'What if we actually went?',
    'No complicated planning. Just two friends, one city, and a questionable number of photographs.',
    'So, I have one very important question for you…',
  ],
  signature: `— ${NAMES.him}`,
  skip: 'Tap to skip',
  next: 'What question?',
};

export const INVITE = {
  question: 'Want to go on a trip to New York with me?',
  yes: "YES, LET'S GO! ✈️",
  no: 'NO 🙃',
  replies: [
    'Wait, are you sure?',
    'Wrong button, perhaps?',
    'The universe disagrees.',
    "I'll pretend I didn't see that.",
    'Nice try!',
    'The tickets are imaginary. And non-refundable.',
    'Try again 😂',
  ],
  finale: 'Meanwhile, the NO button…',
  tired: ['…five more minutes.', 'My knees.', 'I trained for this. Briefly.', 'Please. I have a family of buttons.', 'Zzz…'],
};

export const YES = {
  shout: 'WAIT… YOU SAID YES?!',
  settle: "Well, I guess we're going to New York. ✈️",
  passes: [
    { name: NAMES.her.toUpperCase(), seat: '1A', note: '(WINDOW)' },
    { name: NAMES.him.toUpperCase(), seat: '1B', note: '(LOST THE ARGUMENT)' },
  ],
  passFrom: 'INDIA',
  passTo: 'NEW YORK',
  passFlight: 'FLIGHT FR-2',
  passGate: 'GATE: NOW',
  board: 'Board the plane',
};

export const FLIGHT = {
  mapTitle: 'Next stop: New York City.',
  from: 'India',
  to: 'New York City',
  skip: 'Skip ahead',
  cabin: [
    { who: 'her', text: 'Clouds! Look, clouds!' },
    { who: 'him', text: 'I can see your hair.' },
    { who: 'her', text: 'Great view, right?' },
    { who: 'him', text: 'Tremendous. Very curly.' },
  ] as Line[],
  descent: 'And there it is.',
};

export type Line = { who: 'him' | 'her' | 'painter'; text: string };

export const BRIDGE = {
  number: '01',
  title: 'Brooklyn Bridge',
  text: 'First stop. A walk across the Brooklyn Bridge. Just two friends, the skyline, and probably a hundred photographs.',
  arrive: [
    { who: 'him', text: 'I planned this walk to the minute.' },
    { who: 'her', text: "We're on the wrong side." },
    { who: 'him', text: 'The scenic wrong side.' },
  ] as Line[],
  ready: [{ who: 'him', text: 'Hold still. This is the one.' }] as Line[],
  shutter: 'Take the photo',
  afterPigeon: [
    { who: 'her', text: 'Is my hair okay?' },
    { who: 'him', text: 'Your hair is mostly pigeon.' },
    { who: 'him', text: 'One more photo.' },
    { who: 'her', text: "That's what you said forty photos ago." },
  ] as Line[],
  afterBomb: [
    { who: 'her', text: 'You were holding the camera!' },
    { who: 'him', text: 'I have a gift.' },
  ] as Line[],
  polaroid1: 'Exhibit A: the pigeon',
  polaroid2: 'Photo 41. Ruined. Perfect.',
  souvenir: 'Souvenir collected',
  souvenirName: 'One ruined photo',
  save: 'Save the photo',
};

export const STOPS = [
  { id: 'bridge', no: '01', name: 'Brooklyn Bridge' },
  { id: 'park', no: '02', name: 'Central Park' },
  { id: 'painter', no: '03', name: 'The Painter' },
  { id: 'square', no: '04', name: 'Times Square' },
  { id: 'booth', no: '05', name: 'Photo Booth' },
  { id: 'cafe', no: '06', name: 'Café Break' },
  { id: 'skyline', no: '07', name: 'NYC Skyline' },
] as const;
export type StopId = (typeof STOPS)[number]['id'];

export const JOURNAL = {
  title: 'OUR TRIP',
  open: 'Open the journal',
  close: 'Close the journal',
  collected: 'Collected',
  current: 'You are here',
  visit: 'Visit',
  empty: 'A souvenir will go here.',
  previous: 'Previous stop',
  forward: 'Next stop',
  secret: 'NO buttons spotted',
  secretHint: 'Three are hiding somewhere in the city.',
  secretDone: 'All three found. It has made a friend.',
  ending: 'The last evening',
};

export const COMMON = { continue: 'Continue', save: 'Save', skip: 'Skip', mute: 'Turn sound off', unmute: 'Turn sound on', loading: 'Packing the bags…' };
export const FALLBACK = { note: 'This device is showing the picture-book version.', envelopeAlt: `A cream envelope addressed to ${NAMES.her}, closed with a wine-red wax seal.`, bridgeAlt: `${NAMES.him} and ${NAMES.her} walking side by side across the Brooklyn Bridge on a golden morning.`, photo1Alt: `${NAMES.her} waving on the bridge while a pigeon blocks most of the picture.`, photo2Alt: `${NAMES.him} leaning into ${NAMES.her}'s photo and pulling a face.` };

export const PARK = {
  text: 'Somewhere we could just walk, talk, and forget about everything else for a while.',
  arrive: [
    { who: 'him', text: 'According to my map, this is a shortcut.' },
    { who: 'her', text: 'We passed that rock twice.' },
    { who: 'him', text: 'It is a very popular rock.' },
  ] as Line[],
  hint: 'Swipe up to throw leaves',
  button: 'Throw leaves',
  taunts: [{ who: 'her', text: 'Oh, it is ON.' }, { who: 'him', text: 'I ironed this!' }, { who: 'her', text: 'Missed me!' }, { who: 'him', text: 'There is one in my ear.' }] as Line[],
  after: [
    { who: 'him', text: 'You started it.' },
    { who: 'her', text: 'Your coat was asking for it.' },
    { who: 'him', text: 'The pigeon threw one too.' },
  ] as Line[],
  souvenirName: 'One pressed autumn leaf',
  art: 'A red maple leaf pressed onto a cream card.',
  card: 'Central Park. Leaf fight: a draw.',
  file: 'new-york-trip-central-park.png',
};

export const PAINTER = {
  text: 'Two stools, one painter, and one impossible instruction: sit still.',
  arrive: [
    { who: 'painter', text: 'Finally! Faces with problems. Sit!' },
    { who: 'him', text: 'Is this our good side?' },
    { who: 'painter', text: 'We will find out together.' },
  ] as Line[],
  ask: 'How should he paint you?',
  moods: { classic: 'Classic', dramatic: 'Dramatic', silly: 'Silly' },
  hold: 'Press and hold: sit still',
  holding: 'Still… still…',
  pigeon: { who: 'him', text: 'Nobody move. Something is on me.' } as Line,
  leaf: { who: 'her', text: 'My nose. My NOSE.' } as Line,
  moved: [{ who: 'painter', text: 'You breathed! I saw it!' }, { who: 'painter', text: 'A statue would never do this.' }, { who: 'painter', text: 'Again! With less wobbling!' }] as Line[],
  horror: [
    { who: 'her', text: 'It is… so… confident.' },
    { who: 'him', text: 'I see I have three fingers.' },
    { who: 'painter', text: 'That was the warm-up.' },
  ] as Line[],
  after: [
    { who: 'her', text: 'Okay. That is actually brilliant.' },
    { who: 'painter', text: 'I know.' },
  ] as Line[],
  first: 'The masterpiece',
  firstAlt: 'A very bad stick-figure drawing of a tall person, a short person and a pigeon.',
  second: 'The actual masterpiece',
  secondAlt: `An oil painting of ${NAMES.him} and ${NAMES.her} sitting side by side on two stools.`,
  look: 'Look at the canvas',
  save: 'Save painting',
  souvenirName: 'Two paintings. One is good.',
  file: 'new-york-trip-painting.png',
};

export const SQUARE = {
  text: 'Because every good trip deserves a little chaos.',
  arrive: [
    { who: 'her', text: 'Was that rain?' },
    { who: 'him', text: 'My schedule says sunshine.' },
    { who: 'her', text: 'Your schedule is wet.' },
  ] as Line[],
  hint: 'Tap the glowing billboards',
  boards: {
    air: { label: 'Pigeon Air billboard', line: { who: 'him', text: 'He owns an airline now?' } as Line },
    left: { label: 'Bagel Opera billboard', line: { who: 'her', text: 'Two tickets. With cream cheese.' } as Line },
    right: { label: 'Socks on Ice billboard', line: { who: 'him', text: 'Finally, culture.' } as Line },
  },
  live: 'The big blank screen',
  liveIdle: ['WANTED:', 'TWO TOURISTS'],
  liveOn: 'LIVE · TWO TOURISTS',
  after: [
    { who: 'her', text: 'Is that us?' },
    { who: 'him', text: 'Act famous.' },
  ] as Line[],
  bow: [{ who: 'her', text: 'My people. Thank you. No photos.' }] as Line[],
  souvenirName: 'A tiny billboard ticket',
  art: 'A ticket showing the two friends dancing on a giant billboard.',
  ticket: ['TIMES SQUARE', 'ADMIT TWO TOURISTS', 'ONE NIGHT ONLY'],
  file: 'new-york-trip-times-square.png',
};

export const BOOTH = {
  text: 'Four photos. Zero dignity.',
  arrive: [
    { who: 'him', text: 'We are soaked.' },
    { who: 'her', text: 'Perfect. Photo booth.' },
  ] as Line[],
  coin: 'Drop in a coin',
  seat: [
    { who: 'her', text: 'Can my side of the bench go up?' },
    { who: 'him', text: 'It is a bench.' },
  ] as Line[],
  tabs: { pose: 'Pose', face: 'Face', props: 'Props' },
  poses: { boothPeace: 'Peace signs', boothFolded: 'Back to back', boothBunny: 'Bunny ears', boothStar: 'Movie stars', boothShocked: 'Shocked', boothLaugh: 'Mid-laugh' } as Record<string, string>,
  faces: { smile: 'Smiling', serious: 'Very serious', surprise: 'Amazed', laugh: 'Laughing' } as Record<string, string>,
  props: { sunglasses: 'Sunglasses', party_hat: 'Party hat', bow_tie: 'Bow tie', moustache: 'Moustache', foam_crown: 'Foam crown', pigeon: 'Pigeon' } as Record<string, string>,
  surprise: 'Surprise us',
  shoot: 'Take photo',
  of: 'of 4',
  keep: 'Keep it',
  retake: 'Retake (once)',
  accident: { who: 'her', text: 'WHO LET HIM IN?' } as Line,
  developing: 'Developing…',
  filters: { warm: 'Warm', mono: 'Black & white', vintage: 'Vintage' },
  strip: 'KRISHNA & SHIVANK',
  strip2: 'NEW YORK',
  strip3: 'CERTIFIED TOURISTS',
  save: 'Save photo strip',
  stripAlt: 'A photo-booth strip with four pictures of the two friends.',
  after: [
    { who: 'him', text: 'I blinked in all four.' },
    { who: 'her', text: 'Consistency. I respect it.' },
  ] as Line[],
  souvenirName: 'One certified photo strip',
  file: 'new-york-trip-photo-strip.png',
};

export const CAFE = {
  text: 'Coffee, conversations, and absolutely no rush to leave.',
  arrive: [
    { who: 'him', text: 'I planned this rain, by the way.' },
    { who: 'her', text: 'Of course you did.' },
  ] as Line[],
  hint: 'Draw on the foggy window, or tap a cup',
  cupHim: `${NAMES.him}'s coffee`,
  cupHer: `${NAMES.her}'s coffee`,
  drawn: 'Done drawing',
  chat: [{ who: 'her', text: 'That is my seventh sip.' }, { who: 'him', text: 'You are counting?' }, { who: 'her', text: 'Best table in the city.' }] as Line[],
  ask: { who: 'her', text: 'Should I tell him?' } as Line,
  tell: 'Tell him',
  dont: 'Absolutely not',
  told: [
    { who: 'her', text: 'You have a foam moustache.' },
    { who: 'him', text: 'It suits me.' },
  ] as Line[],
  untold: [
    { who: 'him', text: 'Why is everyone smiling at me?' },
    { who: 'her', text: 'You just have that face.' },
  ] as Line[],
  napkin: 'The Slow Cup. Still raining. No complaints.',
  art: 'A paper napkin with a small ink doodle.',
  souvenirName: 'A napkin doodle',
  file: 'new-york-trip-napkin.png',
};

export const SKYLINE = {
  text: 'And finally, a view worth remembering.',
  arrive: [
    { who: 'her', text: 'It stopped raining!' },
    { who: 'him', text: 'Exactly on schedule.' },
  ] as Line[],
  hint: 'Drag across the sky to bring on the night',
  slider: 'Time of evening',
  ready: [
    { who: 'him', text: 'Okay. This one deserves a photo.' },
    { who: 'her', text: 'Fine. One.' },
  ] as Line[],
  shutter: 'Take the photo',
  postcard: 'Greetings from the top',
  after: [
    { who: 'him', text: 'One more?' },
    { who: 'her', text: 'There it is.' },
  ] as Line[],
  art: 'A postcard of the two friends in front of the city lights.',
  souvenirName: 'A skyline postcard',
  file: 'new-york-trip-skyline.png',
};

export const CAMEO = { label: 'A NO button, hiding', text: 'NO 🙃', caught: ['You saw nothing.', 'I live here now.', 'Fine. You win.'] };

export const FINAL = {
  lines: [
    { who: 'her', text: 'Best trip I never packed for.' },
    { who: 'him', text: 'The pigeon had two slices.' },
  ] as Line[],
  text: "Maybe it's just a virtual trip for now... But who knows where the next adventure takes us?",
  seat: "Until then, I'll save you the window seat.",
  accepted: 'Trip accepted. ✈️',
  credit: 'Made by Shivank, with a little effort and a lot of friendship.',
  journal: 'Open our journal',
  strip: 'Save the photo strip',
  again: 'Travel again',
};
