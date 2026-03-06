import { useState, useEffect } from 'react'
import axios from 'axios'
import { ChevronRight, RefreshCw } from 'lucide-react'
import './App.css'

const API_BASE = 'http://localhost:8000/api'

interface TestType {
  question_count: number
  filename: string
  description: {
    zh: string
    en: string
  }
}

interface Question {
  id: number
  text: string
  options: string[]
  dimension: string
}

interface Result {
  mbti_type: string
  name: string
  description: string
}

function App() {
  const [step, setStep] = useState<'selection' | 'testing' | 'result'>('selection')
  const [tests, setTests] = useState<TestType[]>([])
  const [currentTest, setCurrentTest] = useState<TestType | null>(null)
  const [questions, setQuestions] = useState<Question[]>([])
  const [currentIndex, setCurrentIndex] = useState(0)
  const [answers, setAnswers] = useState<{question_id: number, choice: number}[]>([])
  const [result, setResult] = useState<Result | null>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    fetchTests()
  }, [])

  const fetchTests = async () => {
    try {
      const res = await axios.get(`${API_BASE}/tests`)
      setTests(res.data)
    } catch (err) {
      console.error('Failed to fetch tests', err)
    }
  }

  const startTest = async (test: TestType) => {
    setLoading(true)
    try {
      const res = await axios.get(`${API_BASE}/questions/${test.filename}`)
      setQuestions(res.data)
      setCurrentTest(test)
      setAnswers([])
      setCurrentIndex(0)
      setStep('testing')
    } catch (err) {
      console.error('Failed to fetch questions', err)
    } finally {
      setLoading(false)
    }
  }

  const handleAnswer = (choice: number) => {
    const newAnswers = [...answers, { question_id: questions[currentIndex].id, choice }]
    setAnswers(newAnswers)

    if (currentIndex < questions.length - 1) {
      setCurrentIndex(currentIndex + 1)
    } else {
      submitTest(newAnswers)
    }
  }

  const submitTest = async (finalAnswers: {question_id: number, choice: number}[]) => {
    setLoading(true)
    try {
      const res = await axios.post(`${API_BASE}/submit`, {
        test_type: currentTest?.filename,
        answers: finalAnswers
      })
      setResult(res.data)
      setStep('result')
    } catch (err) {
      console.error('Failed to submit test', err)
    } finally {
      setLoading(false)
    }
  }

  const reset = () => {
    setStep('selection')
    setCurrentTest(null)
    setResult(null)
    setAnswers([])
    setCurrentIndex(0)
  }

  return (
    <div className="container">
      <h1 className="title">MBTI 人格测试</h1>
      
      {step === 'selection' && (
        <>
          <p className="subtitle">选择一个测试版本开始探索你的内心世界</p>
          <div className="test-list">
            {tests.map((test) => (
              <button 
                key={test.filename} 
                className="test-button"
                onClick={() => startTest(test)}
              >
                <span>{test.description.zh} ({test.question_count}题)</span>
                <ChevronRight size={20} />
              </button>
            ))}
          </div>
        </>
      )}

      {step === 'testing' && questions.length > 0 && (
        <>
          <div className="progress-bar">
            <div 
              className="progress-fill" 
              style={{ width: `${(currentIndex / questions.length) * 100}%` }}
            ></div>
          </div>
          <p className="subtitle">第 {currentIndex + 1} / {questions.length} 题</p>
          <div className="question-text">{questions[currentIndex].text}</div>
          <div className="options-list">
            {questions[currentIndex].options.map((opt, idx) => (
              <button 
                key={idx} 
                className="option-button"
                onClick={() => handleAnswer(idx)}
              >
                {opt}
              </button>
            ))}
          </div>
        </>
      )}

      {step === 'result' && result && (
        <div className="result-card">
          <p className="subtitle">你的测试结果是：</p>
          <div className="result-type">{result.mbti_type}</div>
          <div className="result-name">{result.name}</div>
          <div className="result-desc">{result.description}</div>
          <button className="restart-button" onClick={reset}>
            <RefreshCw size={16} style={{ marginRight: '8px' }} />
            重新测试
          </button>
        </div>
      )}

      {loading && <div style={{ marginTop: '20px' }}>正在加载中...</div>}
    </div>
  )
}

export default App