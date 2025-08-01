import React from 'react';
import PoseViewer from './PoseViewer';
import './App.css';

function App() {
    return (
        <div className="App">
            <header className="App-header">
                <h1>ASD Therapy Session Comparison</h1>
            </header>
            <main>
                <PoseViewer />
            </main>
        </div>
    );
}

export default App;