import { useState } from 'react'
import axios from 'axios'
import './App.css'

// --- 1. SMART PARSER COMPONENT (Must be defined BEFORE 'App') ---
const parseAnswerWithSource = (text) => {
  // Regex to find [SOURCE: filename]
  const regex = /\[SOURCE:\s*(.*?)\]/g;
  
  // Split the text by the tag
  const parts = text.split(regex);

  // If no source found, just return text
  if (parts.length === 1) return text;

  // If found, map through parts to build the UI
  return parts.map((part, index) => {
    // Even indices are normal text
    if (index % 2 === 0) {
      return <span key={index}>{part}</span>;
    } 
    // Odd indices are the filenames captured by Regex
    else {
      const fileName = part.trim();
      // Ensure this URL matches your backend port (8000)
      const downloadUrl = `http://127.0.0.1:8000/files/${fileName}`;
      
      return (
        <a 
          key={index} 
          href={downloadUrl} 
          download={fileName}
          target="_blank" 
          rel="noopener noreferrer"
          style={{
            marginLeft: '10px',
            padding: '5px 12px',
            backgroundColor: '#007bff',
            color: 'white',
            borderRadius: '20px',
            textDecoration: 'none',
            fontSize: '0.85em',
            fontWeight: 'bold',
            display: 'inline-flex',
            alignItems: 'center',
            cursor: 'pointer',
            boxShadow: '0 2px 4px rgba(0,0,0,0.2)'
          }}
        >
          📄 Proof: {fileName}
        </a>
      );
    }
  });
};

// --- 2. MAIN APP COMPONENT ---
function App() {
  const [query, setQuery] = useState('')
  const [answer, setAnswer] = useState('')
  const [loading, setLoading] = useState(false)
  const [file, setFile] = useState(null)
  const [uploadStatus, setUploadStatus] = useState('')

  // Handle File Upload
  const handleUpload = async () => {
    if (!file) return;
    setUploadStatus('Uploading...')
    
    const formData = new FormData();
    formData.append('file', file);

    try {
      await axios.post('http://127.0.0.1:8000/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setUploadStatus('✅ File Uploaded & Read by AI!')
    } catch (error) {
      console.error(error);
      setUploadStatus('❌ Upload Failed')
    }
  }

  // Handle Search
  const handleSearch = async () => {
    if (!query) return;
    setLoading(true);
    setAnswer('');
    
    try {
      const res = await axios.get(`http://127.0.0.1:8000/search?query=${query}`);
      setAnswer(res.data.answer);
    } catch (error) {
      console.error(error);
      setAnswer('❌ Error connecting to the Brain.');
    }
    setLoading(false);
  }

  return (
    <div style={{ maxWidth: '800px', margin: '0 auto', padding: '20px', fontFamily: 'Arial, sans-serif' }}>
      
      {/* HEADER */}
      <div style={{ textAlign: 'center', marginBottom: '40px' }}>
        <h1 style={{ color: '#4285F4', marginBottom: '10px' }}>🧠 GIETU Campus Brain</h1>
        <p style={{ color: '#666' }}>Upload a notice, then ask a question.</p>
      </div>

      {/* SECTION 1: UPLOAD */}
      <div style={{ background: '#f8f9fa', padding: '25px', borderRadius: '12px', marginBottom: '30px', border: '1px solid #e9ecef' }}>
        <h3 style={{ margin: '0 0 15px 0', color: '#333' }}>📂 Step 1: Upload Notice</h3>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <input 
            type="file" 
            onChange={(e) => setFile(e.target.files[0])} 
          />
          <button 
            onClick={handleUpload}
            style={{ 
              padding: '10px 20px', 
              background: '#2d3436', 
              color: 'white', 
              border: 'none', 
              borderRadius: '6px', 
              cursor: 'pointer',
              fontWeight: 'bold'
            }}
          >
            Upload
          </button>
        </div>
        <p style={{ marginTop: '15px', fontWeight: 'bold', color: uploadStatus.includes('Failed') ? 'red' : 'green' }}>
          {uploadStatus}
        </p>
      </div>

      {/* SECTION 2: SEARCH */}
      <div style={{ background: 'white', border: '1px solid #ddd', padding: '30px', borderRadius: '12px', boxShadow: '0 8px 16px rgba(0,0,0,0.05)' }}>
        <h3 style={{ margin: '0 0 15px 0', color: '#333' }}>🔍 Step 2: Student Search</h3>
        <div style={{ display: 'flex', gap: '10px' }}>
          <input 
            type="text" 
            placeholder="e.g., When is the B.Tech Exam?" 
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            style={{ flex: 1, padding: '15px', fontSize: '16px', borderRadius: '8px', border: '2px solid #eee', outline: 'none' }}
            onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
          />
          <button 
            onClick={handleSearch}
            disabled={loading}
            style={{ 
              padding: '15px 30px', 
              background: '#4285F4', 
              color: 'white', 
              border: 'none', 
              borderRadius: '8px', 
              cursor: 'pointer', 
              fontSize: '16px',
              fontWeight: 'bold',
              opacity: loading ? 0.7 : 1
            }}
          >
            {loading ? 'Thinking...' : 'Search'}
          </button>
        </div>

        {/* RESULT CARD - FIXED! */}
        {answer && (
          <div style={{ marginTop: '25px', padding: '20px', background: '#eef2ff', borderRadius: '12px', borderLeft: '6px solid #4285F4' }}>
            <strong style={{ display: 'block', marginBottom: '10px', color: '#4285F4' }}>🤖 AI Answer:</strong>
            <p style={{ fontSize: '18px', lineHeight: '1.6', color: '#2d3436' }}>
                {/* THIS IS THE FIX: We now call the function! */}
                {parseAnswerWithSource(answer)}
            </p>
          </div>
        )}
      </div>

    </div>
  )
}

export default App