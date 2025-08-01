import React, { useRef, useEffect, useState } from 'react';

const POSE_CONNECTIONS = [
    [1, 8], [1, 2], [1, 5], [2, 3], [3, 4], [5, 6], [6, 7],
    [8, 9], [9, 10], [10, 11], [8, 12], [12, 13], [13, 14],
    [1, 0], [0, 15], [15, 17], [0, 16], [16, 18],
    [11, 24], [11, 22], [22, 23], [14, 21], [14, 19], [19, 20]
];

const SKELETON_COLORS = ['#ff0000', '#00ff00', '#0000ff', '#ffff00', '#ff00ff', '#00ffff'];

const PoseViewer = () => {
    const canvas1Ref = useRef(null);
    const canvas2Ref = useRef(null);
    const [session1, setSession1] = useState(null);
    const [session2, setSession2] = useState(null);
    const [frame, setFrame] = useState(0);
    const animationFrameId = useRef(null);

    const fetchSessions = async () => {
        try {
            const response = await fetch('http://127.0.0.1:8000/session_pairs/get_session_pair/');
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            const data = await response.json();
            setSession1(data.session_1);
            setSession2(data.session_2);
            setFrame(0);
        } catch (error) {
            console.error("Error fetching session data:", error);
        }
    };

    const drawSkeletonsForFrame = (ctx, frameData) => {
        if (!frameData || frameData.length === 0) return;

        // Loop through each person's keypoints in the frame data
        frameData.forEach((keypoints, index) => {
            const color = SKELETON_COLORS[index % SKELETON_COLORS.length];
            drawSingleSkeleton(ctx, keypoints, color);
        });
    };

    const drawSingleSkeleton = (ctx, keypoints, color) => {
        const keypointThreshold = 0.1;

        // Draw connections
        ctx.strokeStyle = color;
        ctx.lineWidth = 2;
        POSE_CONNECTIONS.forEach(([p1, p2]) => {
            const x1 = keypoints[p1 * 3];
            const y1 = keypoints[p1 * 3 + 1];
            const c1 = keypoints[p1 * 3 + 2];
            const x2 = keypoints[p2 * 3];
            const y2 = keypoints[p2 * 3 + 1];
            const c2 = keypoints[p2 * 3 + 2];

            if (c1 > keypointThreshold && c2 > keypointThreshold) {
                ctx.beginPath();
                ctx.moveTo(x1, y1);
                ctx.lineTo(x2, y2);
                ctx.stroke();
            }
        });

        // Draw keypoints
        ctx.fillStyle = color;
        for (let i = 0; i < keypoints.length; i += 3) {
            if (keypoints[i + 2] > keypointThreshold) {
                ctx.beginPath();
                ctx.arc(keypoints[i], keypoints[i + 1], 4, 0, 2 * Math.PI);
                ctx.fill();
            }
        }
    };

    useEffect(() => {
        const render = () => {
            if (session1 && session1.data && session2 && session2.data) {
                const ctx1 = canvas1Ref.current.getContext('2d');
                const ctx2 = canvas2Ref.current.getContext('2d');

                ctx1.fillStyle = 'black';
                ctx1.fillRect(0, 0, ctx1.canvas.width, ctx1.canvas.height);
                ctx2.fillStyle = 'black';
                ctx2.fillRect(0, 0, ctx2.canvas.width, ctx2.canvas.height);

                const frameData1 = session1.data[frame % session1.data.length];
                const frameData2 = session2.data[frame % session2.data.length];

                drawSkeletonsForFrame(ctx1, frameData1);
                drawSkeletonsForFrame(ctx2, frameData2);

                setFrame(prevFrame => prevFrame + 1);
            }
            animationFrameId.current = requestAnimationFrame(render);
        };

        animationFrameId.current = requestAnimationFrame(render);
        return () => {
            if (animationFrameId.current) {
                cancelAnimationFrame(animationFrameId.current);
            }
        };
    }, [session1, session2, frame]);

    return (
        <div>
            <button onClick={fetchSessions}>Load New Sessions</button>
            <div style={{ display: 'flex', marginTop: '20px', justifyContent: 'center' }}>
                <div style={{ textAlign: 'center' }}>
                    <h3>{session1 ? session1.name : "Session 1"}</h3>
                    <canvas ref={canvas1Ref} width="640" height="480" />
                </div>
                <div style={{ marginLeft: '20px', textAlign: 'center' }}>
                    <h3>{session2 ? session2.name : "Session 2"}</h3>
                    <canvas ref={canvas2Ref} width="640" height="480" />
                </div>
            </div>
        </div>
    );
};

export default PoseViewer;
