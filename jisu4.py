import React, { useState, useEffect, useRef } from 'react';
import { Trophy, AlertTriangle, RefreshCcw, CheckCircle2, BrainCircuit, Loader2 } from 'lucide-react';

/**
 * KaTeX 로딩 상태 관리를 위한 전역 변수
 */
let isKatexLoading = false;
let isKatexLoaded = false;
const katexListeners = [];

const loadKatex = () => {
  if (isKatexLoaded) return Promise.resolve();
  if (isKatexLoading) {
    return new Promise((resolve) => katexListeners.push(resolve));
  }

  isKatexLoading = true;
  return new Promise((resolve) => {
    const link = document.createElement("link");
    link.rel = "stylesheet";
    link.href = "https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.css";
    link.crossOrigin = "anonymous";
    document.head.appendChild(link);

    const script = document.createElement("script");
    script.src = "https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.js";
    script.crossOrigin = "anonymous";
    script.async = true;
    script.onload = () => {
      const autoRenderScript = document.createElement("script");
      autoRenderScript.src = "https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/contrib/auto-render.min.js";
      autoRenderScript.crossOrigin = "anonymous";
      autoRenderScript.async = true;
      autoRenderScript.onload = () => {
        isKatexLoaded = true;
        isKatexLoading = false;
        resolve();
        katexListeners.forEach(l => l());
      };
      document.body.appendChild(autoRenderScript);
    };
    document.body.appendChild(script);
  });
};

/**
 * 수식 렌더링 컴포넌트
 */
const MathText = ({ text, className = "" }) => {
  const containerRef = useRef(null);
  const [ready, setReady] = useState(isKatexLoaded);

  useEffect(() => {
    if (!ready) {
      loadKatex().then(() => setReady(true));
    }
  }, [ready]);

  useEffect(() => {
    if (ready && containerRef.current && window.renderMathInElement) {
      window.renderMathInElement(containerRef.current, {
        delimiters: [
          { left: "$$", right: "$$", display: true },
          { left: "$", right: "$", display: false },
        ],
        throwOnError: false,
      });
    }
  }, [text, ready]);

  return (
    <span ref={containerRef} className={className}>
      {text}
    </span>
  );
};

// --- 메인 앱 컴포넌트 ---
export default function App() {
  const [score, setScore] = useState(0);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [status, setStatus] = useState('idle'); // 'idle', 'correct', 'wrong', 'finished'
  const [aiHint, setAiHint] = useState('');
  const [aiReport, setAiReport] = useState('');
  const [isLoadingAi, setIsLoadingAi] = useState(false);
  const [wrongAnswers, setWrongAnswers] = useState([]);
  const apiKey = ""; // API key provided by the environment

  const questions = [
    { q: "$2^3 \\times 2^4$을 간단히 하면?", a: "$2^7$", o: ["$2^{12}$", "$2^7$", "$2^1$", "$4^7$"], ex: "지수법칙(1): 밑이 같을 때 곱셈은 지수끼리 더합니다. $3+4=7$." },
    { q: "$a^5 \\times a$를 간단히 하면?", a: "$a^6$", o: ["$a^5$", "$a^4$", "$a^6$", "$2a^5$"], ex: "$a$는 $a^1$과 같습니다. $5+1=6$." },
    { q: "$(x^2)^3$을 간단히 하면?", a: "$x^6$", o: ["$x^5$", "$x^6$", "$x^8$", "$x^9$"], ex: "지수법칙(2): 거듭제곱의 거듭제곱은 지수끼리 곱합니다. $2 \\times 3=6$." },
    { q: "$y^{10} \\div y^2$을 간단히 하면?", a: "$y^8$", o: ["$y^{12}$", "$y^5$", "$y^8$", "$y^{20}$"], ex: "지수법칙(3): 나눗셈은 지수끼리 뺍니다. $10-2=8$." },
    { q: "$a^3 \\div a^3$의 값은?", a: "1", o: ["0", "1", "$a$", "$a^6$"], ex: "지수법칙(3): 지수가 같을 때 나눗셈의 결과는 항상 1입니다." },
    { q: "$x^2 \\div x^5$를 간단히 하면?", a: "$\\frac{1}{x^3}$", o: ["$x^3$", "$\\frac{1}{x^7}$", "$\\frac{1}{x^3}$", "1"], ex: "지수법칙(3): 나눗셈에서 뒤의 지수가 더 크면 분모에서 지수를 뺍니다. $\\frac{1}{x^{5-2}} = \\frac{1}{x^3}$." },
    { q: "$(ab)^4$를 간단히 하면?", a: "$a^4b^4$", o: ["$ab^4$", "$a^4b$", "$a^4b^4$", "$4ab$"], ex: "지수법칙(4): 괄호 안의 모든 항에 지수를 분배합니다." },
    { q: "$\\left(\\frac{x}{y}\\right)^3$을 간단히 하면?", a: "$\\frac{x^3}{y^3}$", o: ["$\\frac{x}{y^3}$", "$\\frac{x^3}{y}$", "$\\frac{x^3}{y^3}$", "$xy^3$"], ex: "지수법칙(4): 분자, 분모에 각각 지수를 적용합니다." },
    { q: "$(-2a)^3$을 간단히 하면?", a: "$-8a^3$", o: ["$-6a^3$", "$-8a^3$", "$8a^3$", "$-2a^3$"], ex: "부호도 거듭제곱합니다. $(-2)^3 = -8$입니다." },
    { q: "$(3x^2)^2$을 간단히 하면?", a: "$9x^4$", o: ["$6x^4$", "$9x^2$", "$9x^4$", "$3x^4$"], ex: "숫자 3도 제곱하고, $x^2$도 제곱합니다. $3^2=9, (x^2)^2=x^4$." },
    { q: "$a^2 \\times a^x = a^{10}$일 때, $x$의 값은?", a: "8", o: ["5", "8", "12", "20"], ex: "$2+x=10$이 되어야 하므로 $x=8$입니다." },
    { q: "$(b^x)^3 = b^{15}$일 때, $x$의 값은?", a: "5", o: ["5", "12", "18", "45"], ex: "$x \\times 3 = 15$이므로 $x=5$입니다." },
    { q: "$2^3 \\times 5^3$을 간단히 하면?", a: "$10^3$", o: ["$7^3$", "$10^3$", "$10^6$", "$10^9$"], ex: "지수가 같으면 밑끼리 곱할 수 있습니다. $(2 \\times 5)^3 = 10^3$." },
    { q: "$x^8 \\div (x^2)^3$을 간단히 하면?", a: "$x^2$", o: ["$x^3$", "$x^2$", "$x^6$", "$x^{12}$"], ex: "$(x^2)^3 = x^6$이므로 $x^8 \\div x^6 = x^2$입니다." },
    { q: "$2^{10} \\div 2^2 \\div 2^3$의 값은?", a: "$2^5$", o: ["$2^{15}$", "$2^5$", "$2^8$", "$2^0$"], ex: "순서대로 뺍니다. $10-2-3=5$." },
    { q: "$(a^3b^2)^4$를 간단히 하면?", a: "$a^{12}b^8$", o: ["$a^7b^6$", "$a^{12}b^8$", "$a^{12}b^2$", "$a^3b^8$"], ex: "지수를 각각 곱해줍니다. $3 \\times 4=12, 2 \\times 4=8$." },
    { q: "$\\left(\\frac{2}{x^3}\\right)^3$을 간단히 하면?", a: "$\\frac{8}{x^9}$", o: ["$\\frac{6}{x^6}$", "$\\frac{8}{x^6}$", "$\\frac{8}{x^9}$", "$\\frac{2}{x^9}$"], ex: "$2^3=8$이고 $(x^3)^3=x^9$입니다." },
    { q: "$(-x^2y^3)^2$을 간단히 하면?", a: "$x^4y^6$", o: ["$-x^4y^6$", "$x^4y^6$", "$x^4y^5$", "$x^2y^6$"], ex: "음수의 짝수 제곱은 양수가 됩니다." },
    { q: "$3^4 + 3^4 + 3^4$를 거듭제곱으로 나타내면?", a: "$3^5$", o: ["$3^{12}$", "$9^4$", "$3^5$", "$3^7$"], ex: "같은 것을 3번 더하는 것은 3을 곱하는 것과 같습니다. $3 \\times 3^4 = 3^5$." },
    { q: "$4^3$을 밑이 2인 거듭제곱으로 바꾸면?", a: "$2^6$", o: ["$2^5$", "$2^6$", "$2^8$", "$2^{12}$"], ex: "$4=2^2$이므로 $(2^2)^3 = 2^6$입니다." },
    { q: "$8^2 \\times 4^3$을 $2$의 거듭제곱으로 나타내면?", a: "$2^{12}$", o: ["$2^{10}$", "$2^{11}$", "$2^{12}$", "$2^{13}$"], ex: "$(2^3)^2 \\times (2^2)^3 = 2^6 \\times 2^6 = 2^{12}$입니다." },
    { q: "$x^a \\times x^2 = x^8$일 때, $a$는?", a: "6", o: ["4", "6", "10", "16"], ex: "$a+2=8$이므로 $a=6$입니다." },
    { q: "$(a^2)^b = a^{10}$일 때, $b$는?", a: "5", o: ["5", "8", "12", "20"], ex: "$2b=10$이므로 $b=5$입니다." },
    { q: "$\\left(\\frac{x^a}{y^2}\\right)^3 = \\frac{x^{12}}{y^6}$일 때, $a$는?", a: "4", o: ["3", "4", "9", "12"], ex: "$3a=12$이므로 $a=4$입니다." },
    { q: "$2^a \\times 3^b = 72$일 때, $a+b$는?", a: "5", o: ["4", "5", "6", "7"], ex: "$72 = 8 \\times 9 = 2^3 \\times 3^2$입니다. $3+2=5$." },
    { q: "$10^5$은 $10^2$의 몇 배인가?", a: "$10^3$배", o: ["$10^7$배", "$10^3$배", "3배", "100배"], ex: "$10^5 \\div 10^2 = 10^3$이므로 $10^3$배입니다." },
    { q: "빛이 초속 $3 \\times 10^5$km로 $10^2$초 동안 간 거리는?", a: "$3 \\times 10^7$km", o: ["$3 \\times 10^3$km", "$3 \\times 10^7$km", "$3 \\times 10^{10}$km", "$300$km"], ex: "$(3 \\times 10^5) \\times 10^2 = 3 \\times 10^7$입니다." },
    { q: "$2^{x+1} = 8$일 때, $x$의 값은?", a: "2", o: ["1", "2", "3", "4"], ex: "$8=2^3$이므로 $x+1=3 \\rightarrow x=2$입니다." },
    { q: "$3^2 \\times 9 = 3^n$일 때, $n$의 값은?", a: "4", o: ["2", "3", "4", "5"], ex: "$9=3^2$이므로 $3^2 \\times 3^2 = 3^4$입니다." },
    { q: "$(x^2y^a)^3 = x^6y^{12}$일 때, $a$의 값은?", a: "4", o: ["3", "4", "9", "36"], ex: "$3a=12$이므로 $a=4$입니다." },
  ];

  const currentQ = questions[currentIndex];

  // Gemini API 호출 함수
  async function callGemini(prompt, systemInstruction = "") {
    const url = `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-09-2025:generateContent?key=${apiKey}`;
    const payload = {
      contents: [{ parts: [{ text: prompt }] }],
      systemInstruction: { parts: [{ text: systemInstruction }] }
    };

    for (let i = 0; i < 5; i++) {
      try {
        const response = await fetch(url, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        const data = await response.json();
        return data.candidates?.[0]?.content?.parts?.[0]?.text || "오류가 발생했습니다.";
      } catch (e) {
        await new Promise(r => setTimeout(r, Math.pow(2, i) * 1000));
      }
    }
    return "연결 실패";
  }

  const handleAnswer = async (selected) => {
    if (status !== 'idle') return;

    if (selected === currentQ.a) {
      setScore(s => s + 5);
      setStatus('correct');
      if (window.confetti) {
        window.confetti({ particleCount: 150, spread: 70, origin: { y: 0.6 } });
      }
      setTimeout(() => {
        if (currentIndex < questions.length - 1) {
          setCurrentIndex(i => i + 1);
          setStatus('idle');
        } else {
          setStatus('finished');
          generateReport();
        }
      }, 1500);
    } else {
      setScore(s => s - 5);
      setWrongAnswers(prev => [...prev, { q: currentQ.q, user: selected, correct: currentQ.a }]);
      setStatus('wrong');
      setIsLoadingAi(true);
      
      const hint = await callGemini(
        `문제: ${currentQ.q}, 학생 오답: ${selected}, 정답: ${currentQ.a}. 
        학생이 왜 틀렸을지 분석하고, 정답을 직접 말하지 말고 한 문장의 친절한 힌트만 줘. 중학교 교육과정(음수지수 제외)에 맞춰 설명해.`,
        "당신은 중등 수학 교사입니다. 지수법칙을 설명합니다."
      );
      setAiHint(hint);
      setIsLoadingAi(false);
    }
  };

  const generateReport = async () => {
    setIsLoadingAi(true);
    const summary = wrongAnswers.map(w => w.q).join(', ');
    const report = await callGemini(
      `학습 결과 요약: ${summary || '완벽함'}. 점수: ${score}점. 
      지수법칙 이해도를 평가하고 격려하는 짧은 총평을 작성해줘. 중학교 수준에 맞춰서.`,
      "교육 컨설턴트 톤으로 작성하세요."
    );
    setAiReport(report);
    setIsLoadingAi(false);
  };

  return (
    <div className={`min-h-screen transition-colors duration-500 flex flex-col items-center justify-center p-4 ${status === 'wrong' ? 'bg-red-950' : 'bg-slate-900'}`}>
      
      {/* Header Info */}
      <div className="w-full max-w-2xl flex justify-between items-center mb-6 bg-slate-800/50 backdrop-blur p-4 rounded-2xl border border-slate-700">
        <div className="flex flex-col">
          <span className="text-slate-400 text-xs font-bold uppercase tracking-widest">진행률</span>
          <span className="text-2xl font-black text-white">{currentIndex + 1} / {questions.length}</span>
        </div>
        <div className="flex flex-col items-end">
          <span className="text-slate-400 text-xs font-bold uppercase tracking-widest">현재 점수</span>
          <span className={`text-3xl font-black ${score >= 0 ? 'text-green-400' : 'text-red-400'}`}>{score}</span>
        </div>
      </div>

      {status !== 'finished' ? (
        <div className={`w-full max-w-2xl bg-white rounded-3xl shadow-2xl overflow-hidden transform transition-all duration-300 ${status === 'wrong' ? 'scale-95 animate-shake' : ''}`}>
          
          {/* Question Box */}
          <div className="p-8 bg-indigo-600 text-white">
            <h2 className="text-2xl font-bold leading-tight mb-2 text-left">
              <MathText text={currentQ.q} />
            </h2>
            <p className="text-indigo-200 text-sm italic">지수법칙을 정확히 적용해 보세요!</p>
          </div>

          <div className="p-8 space-y-4 bg-slate-50">
            {status === 'wrong' ? (
              <div className="space-y-6">
                <div className="bg-red-50 border-l-4 border-red-500 p-6 rounded-xl text-left">
                  <div className="flex items-center gap-2 mb-3">
                    <AlertTriangle className="text-red-600" size={24} />
                    <h3 className="text-red-800 font-bold text-lg">앗! 틀렸습니다. (-5점)</h3>
                  </div>
                  <div className="bg-white p-4 rounded-lg shadow-sm border border-red-100">
                    <p className="text-slate-500 text-xs mb-1 font-bold flex items-center gap-1">
                      <BrainCircuit size={14} className="text-indigo-500" /> AI 선생님의 힌트
                    </p>
                    {isLoadingAi ? (
                      <div className="flex items-center gap-2 text-indigo-500 animate-pulse">
                        <Loader2 className="animate-spin" size={16} /> 분석 중...
                      </div>
                    ) : (
                      <p className="text-slate-700 leading-relaxed italic">{aiHint}</p>
                    )}
                  </div>
                  <div className="mt-4 p-4 bg-slate-100 rounded-lg text-sm text-slate-600">
                    <span className="font-bold text-slate-800">정답 해설:</span> <MathText text={currentQ.ex} />
                  </div>
                </div>
                <button
                  onClick={() => setStatus('idle')}
                  className="w-full py-4 bg-indigo-600 hover:bg-indigo-700 text-white font-black text-xl rounded-2xl shadow-lg transition transform active:scale-95 flex items-center justify-center gap-3"
                >
                  <RefreshCcw /> 다시 도전하기
                </button>
              </div>
            ) : status === 'correct' ? (
              <div className="flex flex-col items-center justify-center py-10 space-y-4">
                <div className="w-20 h-20 bg-green-100 text-green-600 rounded-full flex items-center justify-center animate-bounce">
                  <CheckCircle2 size={48} />
                </div>
                <h3 className="text-2xl font-black text-green-600">정답입니다! (+5점)</h3>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {currentQ.o.map((opt, i) => (
                  <button
                    key={i}
                    onClick={() => handleAnswer(opt)}
                    className="p-5 text-left border-2 border-slate-200 rounded-2xl hover:border-indigo-500 hover:bg-indigo-50 transition-all font-bold text-lg text-slate-700 flex items-center gap-4 group shadow-sm bg-white"
                  >
                    <span className="w-8 h-8 bg-slate-100 group-hover:bg-indigo-600 group-hover:text-white rounded flex items-center justify-center text-sm transition-colors">
                      {String.fromCharCode(65 + i)}
                    </span>
                    <MathText text={opt} />
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>
      ) : (
        <div className="w-full max-w-2xl bg-white rounded-3xl p-10 text-center shadow-2xl space-y-6">
          <Trophy size={80} className="mx-auto text-yellow-400 animate-bounce" />
          <h2 className="text-3xl font-black text-slate-800">수고하셨습니다!</h2>
          
          <div className="bg-slate-100 p-6 rounded-2xl inline-block px-12">
            <span className="text-slate-500 font-bold block mb-1 text-sm uppercase tracking-widest">최종 점수</span>
            <span className="text-6xl font-black text-indigo-600">{score}</span>
          </div>

          <div className="bg-indigo-50 rounded-2xl p-6 text-left border border-indigo-100">
            <h3 className="font-bold text-indigo-900 mb-2 flex items-center gap-2">
              <BrainCircuit size={18} /> AI 총평 리포트
            </h3>
            {isLoadingAi ? (
              <div className="flex items-center gap-2 text-indigo-400">
                <Loader2 className="animate-spin" size={16} /> 분석 중...
              </div>
            ) : (
              <p className="text-indigo-800 text-sm leading-relaxed whitespace-pre-wrap">{aiReport}</p>
            )}
          </div>

          <button
            onClick={() => window.location.reload()}
            className="w-full py-4 bg-slate-800 hover:bg-slate-900 text-white font-bold text-lg rounded-2xl transition active:scale-95"
          >
            다시 시작하기
          </button>
        </div>
      )}

      {/* Footer Info */}
      <div className="mt-6 flex gap-6 text-slate-500 text-xs font-bold uppercase tracking-widest">
        <div className="flex items-center gap-2"><div className="w-2 h-2 bg-green-500 rounded-full"></div> 정답: +5</div>
        <div className="flex items-center gap-2"><div className="w-2 h-2 bg-red-500 rounded-full"></div> 오답: -5</div>
      </div>

      <style>{`
        @keyframes shake {
          0%, 100% { transform: translateX(0); }
          25% { transform: translateX(-10px); }
          75% { transform: translateX(10px); }
        }
        .animate-shake { animation: shake 0.2s ease-in-out infinite; animation-iteration-count: 2; }
      `}</style>
    </div>
  );
}