// Bibliography of the site: one entry per source, used by <Bibliography /> (the references page)
// and <Cite k="…" /> (inline citation that links to its entry).
// `url` is given only for texts their authors or publishers make freely available.

export interface Reference {
  key: string
  short: string // name used in the text: "Toussaint", "Milne et al."
  year: string
  authors: string
  title: string
  venue: string // journal, volume, publisher…
  book?: boolean // title in italics, no quotes
  note?: string
  url?: string
  section: string
}

export const sections: { id: string; title: string; intro?: string }[] = [
  { id: 'rhythm', title: 'Rhythm and evenness' },
  { id: 'sound', title: 'Sound, pitch and tuning' },
  { id: 'scales', title: 'Scales, maximal evenness, Fourier' },
  { id: 'nested', title: 'Nested projections and chord paths',
    intro: 'The closest ancestors of chapters 9 and 15: sets projected twice, with offsets that move continuously.' },
  { id: 'events', title: 'From a continuous signal to events', intro: 'Sources of the decision rules of chapter 7.' },
  { id: 'fourier-rhythm', title: 'Fourier views of rhythm' },
  { id: 'harmony', title: 'Harmony, voice leading, keys' },
  { id: 'data', title: 'Beat tracking and data' },
]

export const references: Reference[] = [
  // rhythm
  { key: 'toussaint2005', short: 'Toussaint', year: '2005', authors: 'G. T. Toussaint',
    title: 'The Euclidean algorithm generates traditional musical rhythms',
    venue: 'Proceedings of BRIDGES: Mathematical Connections in Art, Music and Science', section: 'rhythm',
    url: 'https://cgm.cs.mcgill.ca/~godfried/publications/banff.pdf' },
  { key: 'toussaint2013', short: 'Toussaint', year: '2013', authors: 'G. T. Toussaint',
    title: 'The Geometry of Musical Rhythm: What Makes a "Good" Rhythm Good?', book: true,
    venue: 'CRC Press (2nd ed. 2019)', section: 'rhythm' },
  { key: 'demaine2009', short: 'Demaine et al.', year: '2009',
    authors: 'E. D. Demaine, F. Gomez-Martin, H. Meijer, D. Rappaport, P. Taslakian, G. T. Toussaint, T. Winograd, D. R. Wood',
    title: 'The distance geometry of music', venue: 'Computational Geometry, 42(5)', section: 'rhythm',
    url: 'https://arxiv.org/abs/0705.4085' },
  { key: 'bjorklund2003', short: 'Bjorklund', year: '2003', authors: 'E. Bjorklund',
    title: 'The theory of rep-rate pattern generation in the SNS timing system',
    venue: 'SNS ASD Technical Note, Los Alamos National Laboratory', section: 'rhythm' },
  { key: 'longuet-higgins1984', short: 'Longuet-Higgins and Lee', year: '1984',
    authors: 'H. C. Longuet-Higgins, C. S. Lee', title: 'The rhythmic interpretation of monophonic music',
    venue: 'Music Perception, 1(4)', section: 'rhythm' },

  // sound, pitch, tuning
  { key: 'fourier1822', short: 'Fourier', year: '1822', authors: 'J. Fourier',
    title: 'Théorie analytique de la chaleur', book: true, venue: 'Firmin Didot', section: 'sound' },
  { key: 'fechner1860', short: 'Fechner', year: '1860', authors: 'G. T. Fechner',
    title: 'Elemente der Psychophysik', book: true, venue: 'Breitkopf und Härtel', section: 'sound' },
  { key: 'helmholtz1863', short: 'Helmholtz', year: '1863', authors: 'H. von Helmholtz',
    title: 'On the Sensations of Tone as a Physiological Basis for the Theory of Music', book: true,
    venue: 'English translation by A. J. Ellis, 1875', note: 'Simple frequency ratios and sounds that blend.',
    section: 'sound' },
  { key: 'stevens1937', short: 'Stevens et al.', year: '1937', authors: 'S. S. Stevens, J. Volkmann, E. B. Newman',
    title: 'A scale for the measurement of the psychological magnitude pitch',
    venue: 'Journal of the Acoustical Society of America, 8(3)', section: 'sound' },
  { key: 'plomp1965', short: 'Plomp and Levelt', year: '1965', authors: 'R. Plomp, W. J. M. Levelt',
    title: 'Tonal consonance and critical bandwidth', venue: 'Journal of the Acoustical Society of America, 38(4)',
    section: 'sound' },
  { key: 'attneave1971', short: 'Attneave and Olson', year: '1971', authors: 'F. Attneave, R. K. Olson',
    title: 'Pitch as a medium: a new approach to psychophysical scaling',
    venue: 'American Journal of Psychology, 84(2)', section: 'sound' },
  { key: 'iso16', short: 'ISO 16', year: '1975', authors: 'ISO 16:1975',
    title: 'Acoustics — Standard tuning frequency (Standard musical pitch)', book: true, venue: '', section: 'sound' },
  { key: 'sethares1993', short: 'Sethares', year: '1993', authors: 'W. A. Sethares',
    title: 'Local consonance and the relationship between timbre and scale',
    venue: 'Journal of the Acoustical Society of America, 94(3)', section: 'sound',
    url: 'https://sethares.engr.wisc.edu/paperspdf/consonance.pdf' },

  // scales
  { key: 'carey1989', short: 'Carey and Clampitt', year: '1989', authors: 'N. Carey, D. Clampitt',
    title: 'Aspects of well-formed scales', venue: 'Music Theory Spectrum, 11(2)', section: 'scales' },
  { key: 'clough1991', short: 'Clough and Douthett', year: '1991', authors: 'J. Clough, J. Douthett',
    title: 'Maximally even sets', venue: 'Journal of Music Theory, 35(1/2)', section: 'scales' },
  { key: 'quinn2006', short: 'Quinn', year: '2006–2007', authors: 'I. Quinn',
    title: 'General equal-tempered harmony', venue: 'Perspectives of New Music, 44(2)–45(1)', section: 'scales' },
  { key: 'amiot2007', short: 'Amiot', year: '2007', authors: 'E. Amiot',
    title: 'David Lewin and maximally even sets', venue: 'Journal of Mathematics and Music, 1(3)', section: 'scales' },
  { key: 'amiot2016', short: 'Amiot', year: '2016', authors: 'E. Amiot',
    title: 'Music Through Fourier Space: Discrete Fourier Transform in Music Theory', book: true,
    venue: 'Springer', section: 'scales' },

  // nested projections
  { key: 'douthett2008', short: 'Douthett', year: '2008', authors: 'J. Douthett',
    title: 'Filtered point-symmetry and dynamical voice-leading',
    venue: 'in Music Theory and Mathematics: Chords, Collections, and Transformations, eds. J. Douthett, M. M. Hyde, C. J. Smith, University of Rochester Press',
    section: 'nested' },
  { key: 'yust2013', short: 'Yust', year: '2013', authors: 'J. Yust',
    title: "Tonal prisms: iterated quantization in chromatic tonality and Ravel's 'Ondine'",
    venue: 'Journal of Mathematics and Music, 7(2)', section: 'nested' },
  { key: 'plotkin2019', short: 'Plotkin', year: '2019', authors: 'R. Plotkin',
    title: 'Chord proximity, parsimony, and analysis with filtered point-symmetry',
    venue: 'Music Theory Online, 25(2)', section: 'nested',
    url: 'https://mtosmt.org/issues/mto.19.25.2/mto.19.25.2.plotkin.html' },

  // events
  { key: 'bresenham1965', short: 'Bresenham', year: '1965', authors: 'J. E. Bresenham',
    title: 'Algorithm for computer control of a digital plotter', venue: 'IBM Systems Journal, 4(1)', section: 'events' },
  { key: 'viterbi1967', short: 'Viterbi', year: '1967', authors: 'A. J. Viterbi',
    title: 'Error bounds for convolutional codes and an asymptotically optimum decoding algorithm',
    venue: 'IEEE Transactions on Information Theory, 13(2)', section: 'events' },
  { key: 'gray1987', short: 'Gray', year: '1987', authors: 'R. M. Gray',
    title: 'Oversampled sigma-delta modulation', venue: 'IEEE Transactions on Communications, 35(5)', section: 'events' },
  { key: 'kay1993', short: 'Kay', year: '1993', authors: 'S. M. Kay',
    title: 'Fundamentals of Statistical Signal Processing, Volume I: Estimation Theory', book: true,
    venue: 'Prentice Hall', note: 'Linear model, projectors; the notation of this site.', section: 'events' },
  { key: 'mallat1993', short: 'Mallat and Zhang', year: '1993', authors: 'S. Mallat, Z. Zhang',
    title: 'Matching pursuits with time-frequency dictionaries',
    venue: 'IEEE Transactions on Signal Processing, 41(12)', section: 'events' },
  { key: 'kay1998', short: 'Kay', year: '1998', authors: 'S. M. Kay',
    title: 'Fundamentals of Statistical Signal Processing, Volume II: Detection Theory', book: true,
    venue: 'Prentice Hall', note: 'Threshold detectors.', section: 'events' },
  { key: 'lazar2004', short: 'Lazar and Tóth', year: '2004', authors: 'A. A. Lazar, L. T. Tóth',
    title: 'Perfect recovery and sensitivity analysis of time encoded bandlimited signals',
    venue: 'IEEE Transactions on Circuits and Systems I: Regular Papers, 51(10)',
    note: 'Time encoding machines: integrate-and-fire and crossing detectors that turn a signal into event times.',
    section: 'events' },
  { key: 'kool2019', short: 'Kool et al.', year: '2019', authors: 'W. Kool, H. van Hoof, M. Welling',
    title: 'Stochastic beams and where to find them: the Gumbel-top-k trick for sampling sequences without replacement',
    venue: 'ICML', section: 'events' },

  // Fourier views of rhythm
  { key: 'milne2015', short: 'Milne et al.', year: '2015', authors: 'A. J. Milne, D. Bulger, S. A. Herff, W. A. Sethares',
    title: 'Perfect balance: a novel principle for the construction of musical scales and meters',
    venue: 'Mathematics and Computation in Music (MCM 2015), Lecture Notes in Computer Science, Springer',
    section: 'fourier-rhythm' },
  { key: 'milne2017', short: 'Milne et al.', year: '2017', authors: 'A. J. Milne, D. Bulger, S. A. Herff',
    title: 'Exploring the space of perfectly balanced rhythms and scales',
    venue: 'Journal of Mathematics and Music, 11(2–3)', section: 'fourier-rhythm' },
  { key: 'yust2018', short: 'Yust', year: '2018', authors: 'J. Yust',
    title: 'Organized Time: Rhythm, Tonality, and Form', book: true, venue: 'Oxford University Press',
    section: 'fourier-rhythm' },
  { key: 'gillet-grids', short: 'Gillet', year: '', authors: 'É. Gillet',
    title: 'Grids, topographic drum sequencer', book: true, venue: 'Mutable Instruments (open-source firmware)',
    section: 'fourier-rhythm' },

  // harmony
  { key: 'krumhansl1990', short: 'Krumhansl', year: '1990', authors: 'C. L. Krumhansl',
    title: 'Cognitive Foundations of Musical Pitch', book: true, venue: 'Oxford University Press', section: 'harmony' },
  { key: 'tymoczko2011', short: 'Tymoczko', year: '2011', authors: 'D. Tymoczko',
    title: 'A Geometry of Music: Harmony and Counterpoint in the Extended Common Practice', book: true,
    venue: 'Oxford University Press', section: 'harmony' },

  // beat tracking and data
  { key: 'ellis2007', short: 'Ellis', year: '2007', authors: 'D. P. W. Ellis',
    title: 'Beat tracking by dynamic programming', venue: 'Journal of New Music Research, 36(1)', section: 'data' },
  { key: 'burgoyne2011', short: 'Burgoyne et al.', year: '2011', authors: 'J. A. Burgoyne, J. Wild, I. Fujinaga',
    title: 'An expert ground truth set for audio chord recognition and music analysis', venue: 'ISMIR',
    note: 'McGill Billboard corpus, CC0. Used in chapter 15.', section: 'data' },
  { key: 'declercq2011', short: 'de Clercq and Temperley', year: '2011', authors: 'T. de Clercq, D. Temperley',
    title: 'A corpus analysis of rock harmony', venue: 'Popular Music, 30(1)', section: 'data',
    url: 'https://rockcorpus.midside.com/2011_paper/declercq_temperley_2011.pdf' },
  { key: 'raffel2016', short: 'Raffel', year: '2016', authors: 'C. Raffel',
    title: 'Learning-Based Methods for Comparing Sequences, with Applications to Audio-to-MIDI Alignment and Matching',
    book: true, venue: 'PhD thesis, Columbia University', note: 'Lakh MIDI Dataset, CC BY 4.0.', section: 'data' },
  { key: 'gillick2019', short: 'Gillick et al.', year: '2019',
    authors: 'J. Gillick, A. Roberts, J. Engel, D. Eck, D. Bamman',
    title: 'Learning to groove with inverse sequence transformations', venue: 'ICML', section: 'data',
    note: 'Groove MIDI Dataset, CC BY 4.0: human drum performances with micro-timing. Used in chapter 14. Its models also code a rhythm as a quantised grid plus a continuous timing offset per step, the same split as pattern plus error ε here.',
    url: 'https://arxiv.org/abs/1905.06118' },
]

export const byKey: Record<string, Reference> = Object.fromEntries(references.map((r) => [r.key, r]))
