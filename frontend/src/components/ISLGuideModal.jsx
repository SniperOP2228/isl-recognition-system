import React, { useState } from 'react';
import { X, Search, Sparkles, BookOpen, Hand, Play, Info } from 'lucide-react';

const ISL_GUIDE_DATA = [
  // Alphabets A-Z (Two-Handed)
  {
    sign: 'LETTER_A',
    label: 'Letter A',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Left hand flat palm facing upward/forward. Touch your Right index finger tip directly onto the tip of the left thumb.',
    tip: 'Vowel rule: Thumb = A'
  },
  {
    sign: 'LETTER_B',
    label: 'Letter B',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Both hands join thumb and index fingers to form two touching circles horizontally (like eyeglasses or an 8).',
    tip: 'Both hands form circles'
  },
  {
    sign: 'LETTER_C',
    label: 'Letter C',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Both hands (or right hand) curved into a C-shape facing forward.',
    tip: 'Curved fingers forming C'
  },
  {
    sign: 'LETTER_D',
    label: 'Letter D',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Left index finger pointed upright. Right hand forms a curved loop with thumb and index, touching the left index to form a "D".',
    tip: 'Left index vertical, right hand loops'
  },
  {
    sign: 'LETTER_E',
    label: 'Letter E',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Left hand open palm with fingers spread. Touch your Right index finger tip directly onto the tip of the left index finger.',
    tip: 'Vowel rule: Index finger = E'
  },
  {
    sign: 'LETTER_F',
    label: 'Letter F',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Cross the index and middle fingers of your right hand across the index and middle fingers of your left hand (like a hashtag or cross).',
    tip: 'Cross two fingers of both hands'
  },
  {
    sign: 'LETTER_G',
    label: 'Letter G',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Both hands closed into fists with thumbs tucked, placed side by side touching knuckles.',
    tip: 'Two fists touching side-by-side'
  },
  {
    sign: 'LETTER_H',
    label: 'Letter H',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Lay your right flat open hand horizontally across your left flat open hand in a cross/T-shape.',
    tip: 'Right palm across left palm'
  },
  {
    sign: 'LETTER_I',
    label: 'Letter I',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Left open hand: touch your Right index finger tip onto the tip of the left middle finger.',
    tip: 'Vowel rule: Middle finger = I'
  },
  {
    sign: 'LETTER_J',
    label: 'Letter J',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Touch right index to left middle finger (I), then trace a "J" curve down the left palm.',
    tip: 'Trace J on left palm'
  },
  {
    sign: 'LETTER_K',
    label: 'Letter K',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Left index finger extended upright. Right index finger bent and hooked against the left knuckle.',
    tip: 'Right bent index hooked on left index'
  },
  {
    sign: 'LETTER_L',
    label: 'Letter L',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Left flat open hand; Right index finger placed vertically at the base of left palm to form an "L".',
    tip: 'L-shape formed on left hand'
  },
  {
    sign: 'LETTER_M',
    label: 'Letter M',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Lay right hand flat with 3 fingers (index, middle, ring) resting on the left open palm.',
    tip: '3 fingers on open palm'
  },
  {
    sign: 'LETTER_N',
    label: 'Letter N',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Lay right hand flat with 2 fingers (index, middle) resting on the left open palm.',
    tip: '2 fingers on open palm'
  },
  {
    sign: 'LETTER_O',
    label: 'Letter O',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Left open hand: touch your Right index finger tip onto the tip of the left ring finger.',
    tip: 'Vowel rule: Ring finger = O'
  },
  {
    sign: 'LETTER_P',
    label: 'Letter P',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Left index pointed upright. Right thumb and index form a loop touching the top knuckle of left index.',
    tip: 'Loop at top of vertical finger'
  },
  {
    sign: 'LETTER_Q',
    label: 'Letter Q',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Left hand forms a circle (O). Right index hooks into the bottom of the circle to form the tail of Q.',
    tip: 'Circle with tail hooked'
  },
  {
    sign: 'LETTER_R',
    label: 'Letter R',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Right index finger placed in the crook of the left index finger (hooked into left palm).',
    tip: 'Curled index in left palm'
  },
  {
    sign: 'LETTER_S',
    label: 'Letter S',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Left index finger extended horizontally. Right pinky finger hooked over the left index.',
    tip: 'Right pinky hooked on left index'
  },
  {
    sign: 'LETTER_T',
    label: 'Letter T',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Left hand held vertically edge facing out. Right index touches the bottom edge of left hand.',
    tip: 'Index touches lower edge of hand'
  },
  {
    sign: 'LETTER_U',
    label: 'Letter U',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Left open hand: touch your Right index finger tip onto the tip of the left pinky finger.',
    tip: 'Vowel rule: Pinky finger = U'
  },
  {
    sign: 'LETTER_V',
    label: 'Letter V',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Right hand forms a "V" (index + middle fingers extended) resting onto the left open palm.',
    tip: 'V-sign on left palm'
  },
  {
    sign: 'LETTER_W',
    label: 'Letter W',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Interlock the fingers of both hands pointing upwards to form a "W".',
    tip: 'Interlocked upright fingers'
  },
  {
    sign: 'LETTER_X',
    label: 'Letter X',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Cross both index fingers over each other horizontally to form an "X".',
    tip: 'Two crossed index fingers'
  },
  {
    sign: 'LETTER_Y',
    label: 'Letter Y',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Left hand open with thumb and index spread in "L". Right index finger lies in the crook between thumb and index.',
    tip: 'Index lying in L crook'
  },
  {
    sign: 'LETTER_Z',
    label: 'Letter Z',
    category: 'Alphabet',
    type: 'Two-Handed',
    desc: 'Left hand held flat horizontally. Right index and middle finger held vertically like a "Z" zigzag.',
    tip: 'Fingers zigzag on flat hand'
  },

  // Numbers 0-10 (One-Handed)
  {
    sign: 'NUM_0',
    label: 'Number 0',
    category: 'Number',
    type: 'Right Hand',
    desc: 'Curve all fingers of your right hand touching the thumb to form a clear circle "O".',
    tip: 'Circle shape with hand'
  },
  {
    sign: 'NUM_1',
    label: 'Number 1',
    category: 'Number',
    type: 'Right Hand',
    desc: 'Extend your right index finger straight up. Keep other fingers and thumb folded into palm.',
    tip: 'Single index finger up'
  },
  {
    sign: 'NUM_2',
    label: 'Number 2',
    category: 'Number',
    type: 'Right Hand',
    desc: 'Extend your right index and middle fingers straight up in a V-shape. Keep thumb and ring/pinky closed.',
    tip: 'Index and middle fingers up'
  },
  {
    sign: 'NUM_3',
    label: 'Number 3',
    category: 'Number',
    type: 'Right Hand',
    desc: 'Extend thumb, index, and middle fingers upright with palm facing forward (or index, middle, ring).',
    tip: 'Three fingers extended'
  },
  {
    sign: 'NUM_4',
    label: 'Number 4',
    category: 'Number',
    type: 'Right Hand',
    desc: 'Extend all four fingers (index, middle, ring, pinky) straight upright. Fold thumb across palm.',
    tip: 'Four fingers up, thumb folded'
  },
  {
    sign: 'NUM_5',
    label: 'Number 5',
    category: 'Number',
    type: 'Right Hand',
    desc: 'Spread all five fingers wide open with palm facing directly forward toward the camera.',
    tip: 'All 5 fingers open wide'
  },
  {
    sign: 'NUM_6',
    label: 'Number 6',
    category: 'Number',
    type: 'Right Hand',
    desc: 'Touch your right thumb tip to the pinky finger tip, keeping index, middle, and ring fingers up.',
    tip: 'Thumb touches pinky'
  },
  {
    sign: 'NUM_7',
    label: 'Number 7',
    category: 'Number',
    type: 'Right Hand',
    desc: 'Touch your right thumb tip to the ring finger tip, keeping index, middle, and pinky fingers up.',
    tip: 'Thumb touches ring finger'
  },
  {
    sign: 'NUM_8',
    label: 'Number 8',
    category: 'Number',
    type: 'Right Hand',
    desc: 'Touch your right thumb tip to the middle finger tip, keeping other fingers extended.',
    tip: 'Thumb touches middle finger'
  },
  {
    sign: 'NUM_9',
    label: 'Number 9',
    category: 'Number',
    type: 'Right Hand',
    desc: 'Touch your right thumb tip to the index finger tip (classic OK gesture) with 3 fingers up.',
    tip: 'Thumb touches index'
  },
  {
    sign: 'NUM_10',
    label: 'Number 10',
    category: 'Number',
    type: 'Right Hand',
    desc: 'Extend right thumb upright (thumbs-up) and give a slight shake, or flash open and closed hand.',
    tip: 'Thumbs-up gesture'
  },

  // Vocabulary Words
  {
    sign: 'HELLO',
    label: 'HELLO',
    category: 'Word',
    type: 'Right Hand',
    desc: 'Place right open flat palm near your right temple / forehead and wave outward gently towards the viewer.',
    tip: 'Salute / wave from forehead'
  },
  {
    sign: 'THANK_YOU',
    label: 'THANK YOU',
    category: 'Word',
    type: 'Right Hand',
    desc: 'Touch your right flat fingertips to your chin/lips, then move your hand straight forward with palm up.',
    tip: 'Fingertips from chin outward'
  },
  {
    sign: 'GOOD_MORNING',
    label: 'GOOD MORNING',
    category: 'Word',
    type: 'Right Hand',
    desc: 'Right hand gives thumbs up (Good), then right flat hand moves upward like the rising sun.',
    tip: 'Thumbs up then rising gesture'
  },
  {
    sign: 'GOOD_NIGHT',
    label: 'GOOD NIGHT',
    category: 'Word',
    type: 'Right Hand',
    desc: 'Right hand gives thumbs up (Good), then right curved hand drops downward over left arm (sunset).',
    tip: 'Thumbs up then setting gesture'
  },
  {
    sign: 'BROTHER',
    label: 'BROTHER',
    category: 'Word',
    type: 'Right Hand',
    desc: 'Touch right index to right forehead/temple, then bring both index fingers pointing forward side-by-side.',
    tip: 'Forehead touch to parallel index fingers'
  },
  {
    sign: 'SISTER',
    label: 'SISTER',
    category: 'Word',
    type: 'Right Hand',
    desc: 'Touch right index to jawline/chin, then bring both index fingers pointing forward side-by-side.',
    tip: 'Jaw touch to parallel index fingers'
  },
  {
    sign: 'HAPPY',
    label: 'HAPPY',
    category: 'Word',
    type: 'Two-Handed',
    desc: 'Both flat hands with palms facing chest, sweeping upward against chest twice with a smile.',
    tip: 'Upward sweeping chest pats'
  },
  {
    sign: 'HOUSE',
    label: 'HOUSE',
    category: 'Word',
    type: 'Two-Handed',
    desc: 'Both flat hands join fingertips together at a 45-degree angle to form a roof, then move down to form walls.',
    tip: 'Roof and walls gesture'
  },
  {
    sign: 'CAR',
    label: 'CAR',
    category: 'Word',
    type: 'Two-Handed',
    desc: 'Hold both hands in loose fists as if gripping a car steering wheel, and turn it back and forth.',
    tip: 'Steering wheel motion'
  },
  {
    sign: 'BUS',
    label: 'BUS',
    category: 'Word',
    type: 'Two-Handed',
    desc: 'Hold both hands wider as if gripping a large bus steering wheel, with rhythmic bounce.',
    tip: 'Large steering wheel motion'
  },
  {
    sign: 'BOOK',
    label: 'BOOK',
    category: 'Word',
    type: 'Two-Handed',
    desc: 'Place both flat palms together, then open your palms upward keeping pinky edges touching (like opening a book).',
    tip: 'Opening palms like a book'
  },
  {
    sign: 'TEACHER',
    label: 'TEACHER',
    category: 'Word',
    type: 'Two-Handed',
    desc: 'Both hands at temples in flattened O-shape move forward twice (Teach), then flat hands drop down (Person).',
    tip: 'Teach gesture forward'
  },
  {
    sign: 'DOCTOR',
    label: 'DOCTOR',
    category: 'Word',
    type: 'Two-Handed',
    desc: 'Left hand flat palm up. Right index and middle fingers tap on the left inner wrist (checking pulse).',
    tip: 'Tap on left wrist pulse'
  },
  {
    sign: 'FRIEND',
    label: 'FRIEND',
    category: 'Word',
    type: 'Two-Handed',
    desc: 'Hook both index fingers together, then reverse and hook them the other way.',
    tip: 'Interlocking index fingers'
  }
];

export default function ISLGuideModal({ isOpen, onClose, onSelectSign }) {
  const [activeTab, setActiveTab] = useState('All');
  const [searchQuery, setSearchQuery] = useState('');

  if (!isOpen) return null;

  const filteredSigns = ISL_GUIDE_DATA.filter((item) => {
    const matchesTab =
      activeTab === 'All' ||
      (activeTab === 'Alphabet' && item.category === 'Alphabet') ||
      (activeTab === 'Number' && item.category === 'Number') ||
      (activeTab === 'Word' && item.category === 'Word');

    const matchesSearch =
      searchQuery === '' ||
      item.label.toLowerCase().includes(searchQuery.toLowerCase()) ||
      item.desc.toLowerCase().includes(searchQuery.toLowerCase()) ||
      item.sign.toLowerCase().includes(searchQuery.toLowerCase());

    return matchesTab && matchesSearch;
  });

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-fadeIn">
      <div className="relative w-full max-w-4xl bg-slate-900 border border-slate-700/80 rounded-2xl shadow-2xl overflow-hidden flex flex-col max-h-[90vh]">
        {/* Header */}
        <div className="p-5 border-b border-slate-800 flex items-center justify-between bg-slate-900/90">
          <div className="flex items-center space-x-3">
            <div className="p-2 rounded-xl bg-sky-500/10 border border-sky-500/20 text-sky-400">
              <BookOpen className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-white">Indian Sign Language (ISL) Gesture Reference Guide</h2>
              <p className="text-xs text-slate-400">
                Official ISL manual alphabet (two-handed), numbers (0–10), and vocabulary dictionary rules.
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* ISL Rule Callout Banner */}
        <div className="bg-amber-500/10 border-b border-amber-500/20 px-5 py-3 flex items-start space-x-2.5 text-xs text-amber-300">
          <Info className="w-4 h-4 flex-shrink-0 mt-0.5 text-amber-400" />
          <div>
            <span className="font-semibold text-amber-200">Critical ISL Rule: </span>
            Indian Sign Language alphabets (A–Z) are <strong>TWO-HANDED</strong> (left hand acts as canvas, right hand points/touches). Numbers (0–10) are <strong>ONE-HANDED</strong>. If you only raise one hand for letters, the engine will not match ISL alphabet signs.
          </div>
        </div>

        {/* Toolbar: Category Tabs & Search */}
        <div className="p-4 border-b border-slate-800 bg-slate-950/40 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center space-x-1.5">
            {['All', 'Alphabet', 'Number', 'Word'].map((tab) => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition-all ${
                  activeTab === tab
                    ? 'bg-sky-500 text-white shadow-lg shadow-sky-500/30'
                    : 'bg-slate-800/80 text-slate-400 hover:text-slate-200 hover:bg-slate-800'
                }`}
              >
                {tab === 'All'
                  ? 'All Signs'
                  : tab === 'Alphabet'
                  ? 'Alphabets (Two-Handed)'
                  : tab === 'Number'
                  ? 'Numbers (0–10)'
                  : 'Common Words'}
              </button>
            ))}
          </div>

          <div className="relative w-full sm:w-64">
            <Search className="w-3.5 h-3.5 absolute left-3 top-1/2 transform -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              placeholder="Search sign (e.g. A, 5, Hello)..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700/80 rounded-xl pl-9 pr-3 py-1.5 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-sky-500"
            />
          </div>
        </div>

        {/* Scrollable Cards Grid */}
        <div className="flex-1 overflow-y-auto p-5 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredSigns.map((item) => (
            <div
              key={item.sign}
              className="bg-slate-800/70 hover:bg-slate-800 border border-slate-700/60 hover:border-sky-500/50 rounded-2xl p-3.5 transition-all flex flex-col justify-between space-y-2.5 group shadow-lg"
            >
              <div>
                {/* Authentic Gesture Photo */}
                <div className="relative aspect-[4/3] w-full rounded-xl overflow-hidden bg-slate-950 border border-slate-700/80 mb-2.5 shadow-inner">
                  <img
                    src={`/signs/${item.sign}.jpg`}
                    alt={item.label}
                    className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                    loading="lazy"
                    onError={(e) => {
                      e.target.style.display = 'none';
                    }}
                  />
                  <div className="absolute top-2 right-2">
                    <span
                      className={`text-[10px] font-bold px-2.5 py-0.5 rounded-full backdrop-blur-md shadow-md border ${
                        item.type === 'Two-Handed'
                          ? 'bg-emerald-500/80 text-white border-emerald-400/40'
                          : 'bg-sky-500/80 text-white border-sky-400/40'
                      }`}
                    >
                      {item.type}
                    </span>
                  </div>
                </div>

                <div className="flex items-center justify-between mb-1.5">
                  <span className="text-base font-extrabold text-white group-hover:text-sky-300 transition-colors">
                    {item.label}
                  </span>
                  <span className="text-[10px] font-mono text-slate-400 bg-slate-900/60 px-2 py-0.5 rounded">
                    {item.category}
                  </span>
                </div>

                <p className="text-xs text-slate-300 leading-relaxed">{item.desc}</p>
              </div>

              <div className="pt-2 border-t border-slate-700/50 flex items-center justify-between">
                <span className="text-[10px] text-amber-300/90 font-medium">💡 {item.tip}</span>
                <button
                  onClick={() => {
                    onSelectSign(item.sign);
                    onClose();
                  }}
                  className="px-2.5 py-1 rounded-lg bg-sky-600 hover:bg-sky-500 text-white text-[11px] font-semibold transition-all flex items-center space-x-1 shadow-sm shadow-sky-600/30"
                >
                  <Play className="w-3 h-3 fill-current" />
                  <span>Test Sign</span>
                </button>
              </div>
            </div>
          ))}
        </div>

        {/* Footer */}
        <div className="p-3.5 border-t border-slate-800 bg-slate-900/90 flex items-center justify-between text-xs text-slate-400">
          <span>Showing {filteredSigns.length} of {ISL_GUIDE_DATA.length} reference signs</span>
          <button
            onClick={onClose}
            className="px-4 py-1.5 bg-slate-800 hover:bg-slate-700 text-white rounded-xl text-xs font-semibold transition-colors"
          >
            Close Guide
          </button>
        </div>
      </div>
    </div>
  );
}
