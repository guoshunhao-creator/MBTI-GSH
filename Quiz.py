import React, { useState, useEffect } from 'react';

/**
 * MBTI 答题分类程序组件
 * 功能：解析本地 JSON 题库，处理计分逻辑，展示测试结果
 */
const MBTIQuizApp = () => {
  const [questions, setQuestions] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [answers, setAnswers] = useState([]); // 记录每一题的选择：true(是) 或 false(否)
  const [result, setResult] = useState(null);

  // 1. 模拟加载本地 JSON 数据 (实际开发中可通过 fetch("./questions.json") 加载)
  useEffect(() => {
    // 这里替换为你下载的本地数据
    const localData = {
      "MBTI_questions": [
        /* ... 你的 93 题数据 ... */
      ]
    };
    setQuestions(localData.MBTI_questions);
  }, []);

  /**
   * 处理用户选择逻辑
   * @param {boolean} isYes - 用户是否选择了“是”
   */
  const handleSelect = (isYes) => {
    const updatedAnswers = [...answers, isYes];
    setAnswers(updatedAnswers);

    if (currentIndex < questions.length - 1) {
      setCurrentIndex(currentIndex + 1);
    } else {
      calculateMBTI(updatedAnswers);
    }
  };

  /**
   * 核心计分算法
   * 逻辑：根据 dimension 字段分类统计，"是" 增加维度首字母分数，"否" 增加尾字母分数
   * @param {Array} finalAnswers - 用户所有题目的选择结果
   */
  const calculateMBTI = (finalAnswers) => {
    const scoreMap = { E: 0, I: 0, S: 0, N: 0, T: 0, F: 0, J: 0, P: 0 };

    finalAnswers.forEach((isYes, index) => {
      const dim = questions[index].dimension; // 例如 "EI"
      const firstLetter = dim.charAt(0);      // E
      const secondLetter = dim.charAt(1);     // I

      if (isYes) {
        scoreMap[firstLetter]++;
      } else {
        scoreMap[secondLetter]++;
      }
    });

    // 拼接四位性格代码
    const type = 
      (scoreMap.E >= scoreMap.I ? 'E' : 'I') +
      (scoreMap.S >= scoreMap.N ? 'S' : 'N') +
      (scoreMap.T >= scoreMap.F ? 'T' : 'F') +
      (scoreMap.J >= scoreMap.P ? 'J' : 'P');

    setResult(type);
  };

  // --- 界面渲染部分 ---

  if (questions.length === 0) return <div>加载题库中...</div>;

  if (result) {
    return (
      <div className="result-container" style={{ padding: '20px', textAlign: 'center' }}>
        <h2>测试完成！</h2>
        <p>你的 MBTI 性格类型是：</p>
        <h1 style={{ fontSize: '3rem', color: '#007bff' }}>{result}</h1>
        <button onClick={() => window.location.reload()}>重新测试</button>
      </div>
    );
  }

  const currentQ = questions[currentIndex];

  return (
    <div className="quiz-container" style={{ maxWidth: '600px', margin: 'auto', padding: '20px' }}>
      {/* 进度条 */}
      <div style={{ background: '#eee', height: '10px', borderRadius: '5px' }}>
        <div style={{ 
          width: `${((currentIndex + 1) / questions.length) * 100}%`, 
          background: '#007bff', 
          height: '100%', 
          borderRadius: '5px',
          transition: 'width 0.3s' 
        }}></div>
      </div>
      <p>第 {currentIndex + 1} / {questions.length} 题</p>

      {/* 题目展示 */}
      <h3 style={{ margin: '30px 0' }}>{currentQ.question.zh}</h3>

      {/* 选项按钮 */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
        <button 
          onClick={() => handleSelect(true)}
          style={{ padding: '15px', cursor: 'pointer', fontSize: '1rem' }}
        >
          {currentQ.options.zh[0]} (是)
        </button>
        <button 
          onClick={() => handleSelect(false)}
          style={{ padding: '15px', cursor: 'pointer', fontSize: '1rem' }}
        >
          {currentQ.options.zh[1]} (否)
        </button>
      </div>
    </div>
  );
};

export default MBTIQuizApp;