import streamlit as st
import streamlit.components.v1 as components

def render_react_chat():
    react_code = """
    <!DOCTYPE html>
    <html>
    <head>
        <script src="https://unpkg.com/react@18/umd/react.development.js"></script>
        <script src="https://unpkg.com/react-dom@18/umd/react-dom.development.js"></script>
        <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
    </head>
    <body>
        <div id="react-chat"></div>
        <script type="text/babel">
            function ChatApp() {
                const [messages, setMessages] = React.useState([]);
                const [input, setInput] = React.useState('');
                
                return (
                    <div style={{padding: '20px'}}>
                        <div style={{height: '400px', overflowY: 'scroll', border: '1px solid #ccc', padding: '10px'}}>
                            {messages.map((msg, i) => (
                                <div key={i} style={{margin: '10px 0'}}>
                                    <strong>{msg.role}:</strong> {msg.content}
                                </div>
                            ))}
                        </div>
                        <input 
                            value={input}
                            onChange={(e) => setInput(e.target.value)}
                            style={{width: '80%', padding: '10px'}}
                            placeholder="Type message..."
                        />
                        <button onClick={() => {
                            setMessages([...messages, {role: 'user', content: input}]);
                            setInput('');
                        }}>Send</button>
                    </div>
                );
            }
            
            ReactDOM.render(<ChatApp />, document.getElementById('react-chat'));
        </script>
    </body>
    </html>
    """
    
    components.html(react_code, height=500)