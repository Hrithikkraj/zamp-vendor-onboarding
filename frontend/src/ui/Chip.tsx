import type { ComponentPropsWithRef, ReactNode } from 'react'
import { cx } from './cx'

type Props = ComponentPropsWithRef<'button'> & { selected?: boolean; icon?: ReactNode }
export default function Chip({ selected, icon, className, children, type = 'button', ...rest }: Props) {
  return (
    <button type={type} aria-pressed={selected} className={cx('chip', selected && 'chip-active', className)} {...rest}>
      {icon && <span aria-hidden="true">{icon}</span>}
      {children}
    </button>
  )
}
