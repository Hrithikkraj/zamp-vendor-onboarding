import { useState } from 'react'
import ScenarioGallery from '../components/ScenarioGallery'
import SubmissionForm from '../components/SubmissionForm'
import SegmentedControl from '../ui/SegmentedControl'

export default function NewSubmissionPage() {
  const [tab, setTab] = useState<'demo' | 'form'>('demo')
  return (
    <div className="space-y-5">
      <SegmentedControl label="Submission mode" value={tab} onChange={setTab} options={[{ value: 'demo', label: 'Demo scenarios' }, { value: 'form', label: 'Submit a vendor' }]} />
      {tab === 'demo' ? <ScenarioGallery /> : <SubmissionForm />}
    </div>
  )
}
