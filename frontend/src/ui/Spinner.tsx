import { LoaderCircle } from 'lucide-react'
import { cx } from './cx'

export default function Spinner({ size = 20, className }: { size?: number; className?: string }) {
  return <LoaderCircle aria-hidden="true" size={size} strokeWidth={2.25} className={cx('shrink-0 animate-spin', className)} />
}
