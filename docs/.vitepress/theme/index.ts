import { h } from 'vue'
import DefaultTheme from 'vitepress/theme'
import DivisionRows from './components/DivisionRows.vue'
import ClassicRhythms from './components/ClassicRhythms.vue'
import GateDiagram from './components/GateDiagram.vue'
import PeriodFigure from './components/PeriodFigure.vue'
import DetectorDiagram from './components/DetectorDiagram.vue'
import OscillatorListen from './components/OscillatorListen.vue'
import OscillatorLoop from './components/OscillatorLoop.vue'
import OscillatorMoves from './components/OscillatorMoves.vue'
import BankDiagram from './components/BankDiagram.vue'
import OscillatorBank from './components/OscillatorBank.vue'
import OscillatorMachine from './components/OscillatorMachine.vue'
import ReviewMode from './components/ReviewMode.vue'
import type { Theme } from 'vitepress'
import './custom.css'
import ProjectionCircle from './components/ProjectionCircle.vue'
import PatternFourier from './components/PatternFourier.vue'
import StochasticGrid from './components/StochasticGrid.vue'
import EuclidSequencer from './components/EuclidSequencer.vue'
import GrooveLatent from './components/GrooveLatent.vue'
import ThresholdCurve from './components/ThresholdCurve.vue'
import ChordProjection from './components/ChordProjection.vue'
import ProgressionLatent from './components/ProgressionLatent.vue'
import BillboardCharts from './components/BillboardCharts.vue'
import ReceiverChain from './components/ReceiverChain.vue'
import LineProjection from './components/LineProjection.vue'
import ScalarProjection from './components/ScalarProjection.vue'
import ModelDiagram from './components/ModelDiagram.vue'
import NestedDiagram from './components/NestedDiagram.vue'
import GridRuler from './components/GridRuler.vue'
import BinarySteps from './components/BinarySteps.vue'
import KeySet from './components/KeySet.vue'
import ToneSine from './components/ToneSine.vue'
import TwoSines from './components/TwoSines.vue'
import RatioCircle from './components/RatioCircle.vue'
import PatternStrip from './components/PatternStrip.vue'
import GridMap from './components/GridMap.vue'
import StaffSteps from './components/StaffSteps.vue'
import PitchDiagram from './components/PitchDiagram.vue'
import TwoNotes from './components/TwoNotes.vue'
import GridSize from './components/GridSize.vue'
import ChainCircle from './components/ChainCircle.vue'
import HarmonicSound from './components/HarmonicSound.vue'
import TwoSounds from './components/TwoSounds.vue'
import GridCompare from './components/GridCompare.vue'
import LogAxis from './components/LogAxis.vue'
import GridChoice from './components/GridChoice.vue'
import EventGenerator from './components/EventGenerator.vue'
import Bibliography from './components/Bibliography.vue'
import Cite from './components/Cite.vue'
import ScaleCircle from './components/ScaleCircle.vue'

export default {
  extends: DefaultTheme,
  // review mode (select a passage and comment it): on the dev server only, never in the built site
  Layout: () => h(DefaultTheme.Layout, null, { 'layout-bottom': () => (import.meta.env.DEV ? h(ReviewMode) : null) }),
  enhanceApp({ app }) {
    app.component('DivisionRows', DivisionRows)
    app.component('GateDiagram', GateDiagram)
    app.component('PeriodFigure', PeriodFigure)
    app.component('DetectorDiagram', DetectorDiagram)
    app.component('OscillatorListen', OscillatorListen)
    app.component('OscillatorLoop', OscillatorLoop)
    app.component('OscillatorMoves', OscillatorMoves)
    app.component('BankDiagram', BankDiagram)
    app.component('OscillatorBank', OscillatorBank)
    app.component('OscillatorMachine', OscillatorMachine)
    app.component('ClassicRhythms', ClassicRhythms)
    app.component('ProjectionCircle', ProjectionCircle)
    app.component('PatternFourier', PatternFourier)
    app.component('StochasticGrid', StochasticGrid)
    app.component('EuclidSequencer', EuclidSequencer)
    app.component('GrooveLatent', GrooveLatent)
    app.component('ThresholdCurve', ThresholdCurve)
    app.component('ChordProjection', ChordProjection)
    app.component('ProgressionLatent', ProgressionLatent)
    app.component('BillboardCharts', BillboardCharts)
    app.component('ReceiverChain', ReceiverChain)
    app.component('LineProjection', LineProjection)
    app.component('ScalarProjection', ScalarProjection)
    app.component('ModelDiagram', ModelDiagram)
    app.component('NestedDiagram', NestedDiagram)
    app.component('GridRuler', GridRuler)
    app.component('BinarySteps', BinarySteps)
    app.component('TwoSines', TwoSines)
    app.component('ToneSine', ToneSine)
    app.component('KeySet', KeySet)
    app.component('RatioCircle', RatioCircle)
    app.component('PatternStrip', PatternStrip)
    app.component('GridMap', GridMap)
    app.component('StaffSteps', StaffSteps)
    app.component('PitchDiagram', PitchDiagram)
    app.component('TwoNotes', TwoNotes)
    app.component('GridSize', GridSize)
    app.component('ChainCircle', ChainCircle)
    app.component('HarmonicSound', HarmonicSound)
    app.component('TwoSounds', TwoSounds)
    app.component('GridCompare', GridCompare)
    app.component('LogAxis', LogAxis)
    app.component('GridChoice', GridChoice)
    app.component('EventGenerator', EventGenerator)
    app.component('Bibliography', Bibliography)
    app.component('Cite', Cite)
    app.component('ScaleCircle', ScaleCircle)
  },
} satisfies Theme
