import { useEffect, useState } from 'react'
import { api } from '../api/client.js'
import { Button, Card, ErrorBox } from '../components/ui.jsx'

export default function Habits() {
  const [habits, setHabits] = useState([])
  const [newName, setNewName] = useState('')
  const [editing, setEditing] = useState(null) // { id, name } while renaming
  const [error, setError] = useState('')

  const load = () =>
    api('/api/habits?include_archived=true')
      .then(setHabits)
      .catch((err) => setError(err.message))

  useEffect(() => {
    load()
  }, [])

  async function run(request) {
    setError('')
    try {
      await request()
      await load()
    } catch (err) {
      setError(err.message)
    }
  }

  const add = (event) => {
    event.preventDefault()
    run(async () => {
      await api('/api/habits', { method: 'POST', body: { name: newName } })
      setNewName('')
    })
  }
  const patch = (id, body) => run(() => api(`/api/habits/${id}`, { method: 'PATCH', body }))
  const saveRename = () => run(async () => {
    await api(`/api/habits/${editing.id}`, { method: 'PATCH', body: { name: editing.name } })
    setEditing(null)
  })

  return (
    <div className="space-y-4">
      <Card>
        <h1 className="mb-3 text-lg font-semibold">Your habits</h1>
        <form onSubmit={add} className="flex gap-2">
          <input
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
            maxLength={60}
            placeholder="e.g. Morning walk"
            className="flex-1 rounded-lg border border-stone-300 px-3 py-2"
          />
          <Button type="submit" disabled={!newName.trim()}>
            Add
          </Button>
        </form>
      </Card>
      <ErrorBox error={error} />
      <ul className="space-y-2">
        {habits.map((habit) => (
          <li
            key={habit.id}
            className={`flex items-center gap-2 rounded-lg border border-stone-200 bg-white p-3 ${habit.active ? '' : 'opacity-60'}`}
          >
            {editing?.id === habit.id ? (
              <>
                <input
                  value={editing.name}
                  onChange={(e) => setEditing({ ...editing, name: e.target.value })}
                  maxLength={60}
                  className="flex-1 rounded-lg border border-stone-300 px-2 py-1"
                />
                <Button onClick={saveRename}>Save</Button>
                <Button variant="ghost" onClick={() => setEditing(null)}>
                  Cancel
                </Button>
              </>
            ) : (
              <>
                <span className="flex-1">
                  {habit.name} {!habit.active && <span className="text-xs text-stone-500">(archived)</span>}
                </span>
                <Button variant="ghost" onClick={() => setEditing({ id: habit.id, name: habit.name })}>
                  Rename
                </Button>
                <Button variant="ghost" onClick={() => patch(habit.id, { active: !habit.active })}>
                  {habit.active ? 'Archive' : 'Restore'}
                </Button>
              </>
            )}
          </li>
        ))}
      </ul>
    </div>
  )
}
