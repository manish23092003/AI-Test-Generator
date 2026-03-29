import React, { useState } from 'react';
import Editor from '@monaco-editor/react';
import axios from 'axios';
import { FiPlay, FiFileText, FiActivity, FiCopy, FiDownload } from 'react-icons/fi';

const API_BASE = 'http://localhost:8000';

function App() {
  const [language, setLanguage] = useState('python');
  
  const defaultCode = {
    python: '# Write your Python function here\n\ndef add(a, b):\n    return a + b\n',
    javascript: '// Write your JS function here\n\nfunction add(a, b) {\n    return a + b;\n}\nmodule.exports = { add };\n'
  };

  const [code, setCode] = useState(defaultCode.python);
  const [tests, setTests] = useState('');
  const [executionResult, setExecutionResult] = useState(null);
  const [coverageData, setCoverageData] = useState(null);
  
  const [activeTab, setActiveTab] = useState('tests'); // tests, execution, coverage
  const [loading, setLoading] = useState(false);

  // Update default code when language changes
  const handleLanguageChange = (e) => {
    const newLang = e.target.value;
    setLanguage(newLang);
    setCode(defaultCode[newLang]);
    setTests('');
    setExecutionResult(null);
    setCoverageData(null);
  };

  const handleGenerateTests = async () => {
    setLoading(true);
    setActiveTab('tests');
    try {
      const res = await axios.post(`${API_BASE}/generate-tests`, { code, language });
      setTests(res.data.tests);
    } catch (err) {
      setTests(`# Error generating tests:\n${err.message}`);
    }
    setLoading(false);
  };

  const handleRunTests = async () => {
    setLoading(true);
    setActiveTab('execution');
    try {
      const res = await axios.post(`${API_BASE}/run-tests`, { code, tests, language });
      setExecutionResult(res.data);
    } catch (err) {
      setExecutionResult({ error: err.message });
    }
    setLoading(false);
  };

  const handleCheckCoverage = async () => {
    setLoading(true);
    setActiveTab('coverage');
    try {
      const res = await axios.post(`${API_BASE}/coverage`, { code, tests, language });
      setCoverageData(res.data.coverage || res.data);
    } catch (err) {
      setCoverageData({ error: err.message });
    }
    setLoading(false);
  };

  const copyToClipboard = () => {
    navigator.clipboard.writeText(tests);
  };

  const downloadFile = () => {
    const element = document.createElement("a");
    const file = new Blob([tests], {type: 'text/plain'});
    element.href = URL.createObjectURL(file);
    element.download = language === 'python' ? "test_generated.py" : "test_generated.test.js";
    document.body.appendChild(element); // Required for this to work in FireFox
    element.click();
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-900 text-slate-100">
      {/* Header */}
      <header className="px-6 py-4 bg-slate-800 border-b border-slate-700 flex justify-between items-center shadow-md">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-indigo-500/20 flex items-center justify-center text-indigo-400">
            <FiActivity size={20} />
          </div>
          <h1 className="text-xl font-bold bg-gradient-to-r from-indigo-400 to-cyan-400 bg-clip-text text-transparent">
            AI Test Generator
          </h1>
        </div>
        <div className="flex items-center gap-4">
          <select 
            value={language}
            onChange={handleLanguageChange}
            className="bg-slate-700 border border-slate-600 text-white rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          >
            <option value="python">Python</option>
            <option value="javascript">JavaScript</option>
          </select>
          <button 
            onClick={handleGenerateTests}
            disabled={loading}
            className="flex items-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white rounded-md font-medium transition-colors"
          >
            <FiFileText /> Generate Tests
          </button>
          <button 
            onClick={handleRunTests}
            disabled={loading || !tests}
            className="flex items-center gap-2 px-4 py-2 bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white rounded-md font-medium transition-colors"
          >
            <FiPlay /> Run Tests
          </button>
          <button 
            onClick={handleCheckCoverage}
            disabled={loading || !tests}
            className="flex items-center gap-2 px-4 py-2 bg-cyan-600 hover:bg-cyan-700 disabled:opacity-50 text-white rounded-md font-medium transition-colors"
          >
            <FiActivity /> Check Coverage
          </button>
        </div>
      </header>

      {/* Main Content Split */}
      <main className="flex-1 flex overflow-hidden">
        {/* Left Side: Editor */}
        <div className="w-1/2 flex flex-col border-r border-slate-700">
          <div className="px-4 py-2 bg-slate-800/50 border-b border-slate-700 text-sm font-semibold text-slate-400 flex justify-between">
            <span>{language === 'python' ? 'app.py' : 'app.js'}</span>
            <span className="text-xs uppercase">{language}</span>
          </div>
          <div className="flex-1 relative">
            <Editor
              height="100%"
              defaultLanguage={language}
              language={language}
              theme="vs-dark"
              value={code}
              onChange={(val) => setCode(val || '')}
              options={{
                minimap: { enabled: false },
                fontSize: 14,
                padding: { top: 16 },
                scrollBeyondLastLine: false,
              }}
            />
          </div>
        </div>

        {/* Right Side: Output Panels */}
        <div className="w-1/2 flex flex-col bg-slate-800/30">
          {/* Tabs */}
          <div className="flex border-b border-slate-700 bg-slate-800/50 px-2 pt-2">
            <button
              onClick={() => setActiveTab('tests')}
              className={`px-4 py-2 text-sm font-medium rounded-t-md transition-colors ${activeTab === 'tests' ? 'bg-slate-700 text-white' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-700/50'}`}
            >
              Generated Tests
            </button>
            <button
              onClick={() => setActiveTab('execution')}
              className={`px-4 py-2 text-sm font-medium rounded-t-md transition-colors ${activeTab === 'execution' ? 'bg-slate-700 text-white' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-700/50'}`}
            >
              Execution Results
            </button>
            <button
              onClick={() => setActiveTab('coverage')}
              className={`px-4 py-2 text-sm font-medium rounded-t-md transition-colors ${activeTab === 'coverage' ? 'bg-slate-700 text-white' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-700/50'}`}
            >
              Coverage Report
            </button>
          </div>

          <div className="flex-1 overflow-auto p-4 relative">
            {loading ? (
              <div className="absolute inset-0 flex flex-col items-center justify-center bg-slate-900/50 backdrop-blur-sm z-10">
                <div className="w-8 h-8 border-4 border-indigo-500 border-t-transparent rounded-full animate-spin"></div>
                <p className="mt-4 text-indigo-300 font-medium animate-pulse">Processing...</p>
              </div>
            ) : null}

            {activeTab === 'tests' && (
              <div className="h-full flex flex-col">
                <div className="flex justify-end gap-2 mb-2">
                   <button onClick={copyToClipboard} className="p-2 text-slate-400 hover:text-white bg-slate-800 rounded-md transition-colors" title="Copy to clipboard">
                     <FiCopy />
                   </button>
                   <button onClick={downloadFile} className="p-2 text-slate-400 hover:text-white bg-slate-800 rounded-md transition-colors" title="Download file">
                     <FiDownload />
                   </button>
                </div>
                <div className="flex-1 rounded-md overflow-hidden border border-slate-700">
                  <Editor
                    height="100%"
                    defaultLanguage={language}
                    language={language}
                    theme="vs-dark"
                    value={tests}
                    options={{
                      readOnly: true,
                      minimap: { enabled: false },
                      fontSize: 14,
                      scrollBeyondLastLine: false,
                    }}
                  />
                </div>
              </div>
            )}

            {activeTab === 'execution' && (
              <div className="h-full">
                {executionResult ? (
                  <div className="bg-slate-900 rounded-lg p-4 font-mono text-sm shadow-inner overflow-auto h-full text-slate-300 border border-slate-700">
                    <pre className="whitespace-pre-wrap">{executionResult.stdout || executionResult.error || "No output"}</pre>
                    {executionResult.stderr && (
                      <pre className="whitespace-pre-wrap text-red-400 mt-4">{executionResult.stderr}</pre>
                    )}
                  </div>
                ) : (
                  <div className="h-full flex items-center justify-center text-slate-500">
                    Run tests to see execution results
                  </div>
                )}
              </div>
            )}

            {activeTab === 'coverage' && (
              <div className="h-full">
                {coverageData ? (
                  <div className="bg-slate-900 rounded-lg p-4 shadow-inner overflow-auto h-full border border-slate-700">
                    <h3 className="text-lg font-semibold text-white mb-4">Coverage Summary</h3>
                    <pre className="font-mono text-sm text-slate-300 whitespace-pre-wrap">
                      {JSON.stringify(coverageData, null, 2)}
                    </pre>
                  </div>
                ) : (
                  <div className="h-full flex items-center justify-center text-slate-500">
                    Check coverage to see detailed metrics
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
