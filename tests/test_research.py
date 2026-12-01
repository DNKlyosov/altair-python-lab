"""Общие тесты второй части курса. Запуск из корня: unittest discover."""
import importlib.util
import sys
import unittest
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod


# Подключаем тесты двух сквозных кейсов к общему запуску.
for subdir in ('01_maxcut','02_routes'):
    sys.path.insert(0,str(ROOT/'08_research'/subdir))
maxcut_tests=load('maxcut_case_tests','08_research/01_maxcut/tests/test_maxcut.py')
route_tests=load('route_case_tests','08_research/02_routes/tests/test_routes.py')

penalty=load('penalty_model','09_models/01_penalty.py')
pareto=load('pareto_model','09_models/02_pareto.py')
sensitivity=load('sensitivity_model','09_models/03_sensitivity.py')
grover=load('grover_model','10_quantum_research/01_grover_iterations.py')
bell=load('bell_model','10_quantum_research/02_bell_noise.py')
sampling=load('sampling_model','10_quantum_research/03_sampling.py')
fft=load('fft_model','11_signal_research/01_monte_carlo_fft.py')
filters=load('filter_model','11_signal_research/02_filter_tradeoff.py')
parallel=load('parallel_model','12_experiment_tools/01_parallel.py')


class ResearchTests(unittest.TestCase):
    def test_penalty_tie(self):
        self.assertEqual({sum(x) for x in penalty.solve(5)},{2,3})
    def test_penalty_feasibility(self):
        self.assertEqual(penalty.solve(6),[(1,1,0,0)])
    def test_pareto(self):
        rows=pareto.candidates();front=pareto.frontier(rows)
        self.assertEqual(len(rows),42)
        self.assertTrue(all(not any(pareto.dominates(s,r) for s in rows) for r in front))
        self.assertTrue(all(any(pareto.dominates(s,r) for s in front) for r in rows if r not in front))
    def test_pareto_equal_metrics(self):
        self.assertEqual(len(pareto.frontier([('a',1,2),('b',1,2)])),2)
    def test_sensitivity(self):
        self.assertEqual(sensitivity.solve(7)[0],19)
        self.assertEqual(len(sensitivity.solve(7)[1]),3)
        values=[sensitivity.solve(c)[0] for c in range(13)]
        self.assertEqual(values,sorted(values))
    def test_grover_formula(self):
        for n in (2,4,6,8):
            for k in range(15):
                self.assertAlmostEqual(grover.probability(n,0,k),grover.theoretical(n,k))
    def test_grover_exact(self):
        self.assertAlmostEqual(grover.probability(2,3,1),1)
    def test_bell_phase(self):
        np.testing.assert_allclose(bell.probabilities(0,phase=-1),[.5,0,0,.5],atol=1e-14)
        np.testing.assert_allclose(bell.probabilities(0,phase=-1,basis='X'),[0,.5,.5,0],atol=1e-14)
    def test_bell_noise(self):
        np.testing.assert_allclose(bell.probabilities(1),[.25]*4)
        np.testing.assert_allclose(bell.probabilities(0,readout=.5),[.25]*4)
        self.assertAlmostEqual(bell.correlation(bell.probabilities(.2,.1,basis='X')),.8*.8**2)
    def test_sampling_repeatable(self):
        a,r,t=sampling.experiment(100);b,_,_=sampling.experiment(100)
        np.testing.assert_array_equal(a,b);self.assertAlmostEqual(t,.05)
    def test_fft(self):
        self.assertEqual(fft.trials(0,10),[13.]*10)
        self.assertEqual(fft.trials(2,10),fft.trials(2,10))
    def test_filter(self):
        signal=np.arange(9,dtype=float)
        np.testing.assert_allclose(filters.moving_average(signal,1),signal)
        np.testing.assert_allclose(filters.moving_average(np.ones(9),3),np.ones(9))
        self.assertAlmostEqual(filters.moving_average(signal,3).mean(),signal.mean())
    def test_parallel_seed(self):
        self.assertEqual(parallel.trial((42,1000)),parallel.trial((42,1000)))
    @unittest.skipUnless(importlib.util.find_spec('qiskit'),'Qiskit не установлен')
    def test_qaoa_against_qiskit(self):
        # Независимая сверка с Qiskit: q0 в NumPy — старший бит,
        # поэтому отображаем его в кубит N-1 в Qiskit.
        from qiskit import QuantumCircuit
        from qiskit.quantum_info import Statevector
        from maxcut import N,EDGES,landscape,qaoa_p1
        g,b=.23,.41;qc=QuantumCircuit(N);qc.h(range(N))
        for i,j,w in EDGES:qc.rzz(-g*w,N-1-i,N-1-j)
        for i in range(N):qc.rx(2*b,i)
        _,costs=landscape()
        np.testing.assert_allclose(Statevector.from_instruction(qc).probabilities(),qaoa_p1(g,b,costs),atol=1e-12)


def load_tests(loader,tests,pattern):
    suite=unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(ResearchTests))
    suite.addTests(loader.loadTestsFromModule(maxcut_tests))
    suite.addTests(loader.loadTestsFromModule(route_tests))
    return suite
