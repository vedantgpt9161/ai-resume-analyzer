import { RadialBarChart, RadialBar, PolarAngleAxis } from 'recharts'

function getColor(score) {
  if (score >= 75) return '#16a34a'
  if (score >= 50) return '#d97706'
  return '#dc2626'
}

export default function ScoreGauge({ score, label }) {
  const color = getColor(score)
  const data = [{ value: score, fill: color }]

  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      <RadialBarChart
        width={140} height={140}
        cx={70} cy={70} innerRadius={50} outerRadius={65}
        barSize={14} data={data} startAngle={90} endAngle={-270}
      >
        <PolarAngleAxis type="number" domain={[0, 100]} angleAxisId={0} tick={false} />
        <RadialBar dataKey="value" cornerRadius={8} background={{ fill: '#f1f5f9' }} />
      </RadialBarChart>
      <div style={{ marginTop: -90, fontSize: 26, fontWeight: 800, color }}>{score}</div>
      <div style={{ marginTop: 60, fontSize: 13, color: '#64748b', fontWeight: 600 }}>{label}</div>
    </div>
  )
}
